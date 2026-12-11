# -*- coding: utf-8 -*-
"""Lapisan penyimpanan EWS Kelulusan (log pengerjaan + data responden).

Dua backend dengan API identik:
  * Turso (libSQL over HTTP) bila `.streamlit/secrets.toml` punya [turso]
  * SQLite lokal `data/ews.sqlite3` bila tidak (pengembangan lokal / AppTest)

Kenapa Turso: Streamlit Community Cloud memakai filesystem ephemeral, file
SQLite hilang setiap redeploy. Turso memberi penyimpanan persisten tanpa
menambah dependency (cukup `requests`, SQL dikirim ke /v2/pipeline).

Catatan: semua SQL ditulis dengan placeholder `?`; tidak ada interpolasi nilai.
"""

import base64
import json
import sqlite3
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
SQLITE_PATH = ROOT / "data" / "ews.sqlite3"
WIB = timezone(timedelta(hours=7))
LAST_ERROR = None

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS sessions(
        id TEXT PRIMARY KEY,
        first_seen TEXT NOT NULL,
        last_seen TEXT,
        role TEXT,
        user_agent TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY,
        session_id TEXT,
        ts TEXT NOT NULL,
        kind TEXT NOT NULL,
        step INTEGER,
        payload TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS runs(
        id INTEGER PRIMARY KEY,
        session_id TEXT,
        ts TEXT NOT NULL,
        ipk REAL,
        semester INTEGER,
        sks INTEGER,
        beasiswa INTEGER,
        aktivitas TEXT,
        jarak_km REAL,
        durasi_menit REAL,
        vark_json TEXT,
        vark_dominant TEXT,
        prediction TEXT,
        prob REAL
    )""",
    """CREATE TABLE IF NOT EXISTS responses(
        id INTEGER PRIMARY KEY,
        nim TEXT NOT NULL UNIQUE,
        nama TEXT NOT NULL,
        kode_responden TEXT NOT NULL UNIQUE,
        prodi TEXT,
        angkatan INTEGER,
        semester INTEGER,
        ipk REAL,
        sks INTEGER,
        beasiswa INTEGER,
        aktivitas TEXT,
        lat REAL,
        lon REAL,
        jarak_km REAL,
        durasi_menit REAL,
        vark_json TEXT NOT NULL,
        vark_v INTEGER,
        vark_a INTEGER,
        vark_r INTEGER,
        vark_k INTEGER,
        vark_profile TEXT,
        vark_dominant TEXT,
        consent_at TEXT NOT NULL,
        instrument_version TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        duration_seconds INTEGER,
        user_agent TEXT
    )""",
    "CREATE INDEX IF NOT EXISTS idx_events_session ON events(session_id)",
    "CREATE INDEX IF NOT EXISTS idx_events_kind ON events(kind)",
    "CREATE INDEX IF NOT EXISTS idx_runs_ts ON runs(ts)",
]

UPSERT_RESPONSE = """
INSERT INTO responses (
    nim, nama, kode_responden, prodi, angkatan, semester, ipk, sks, beasiswa,
    aktivitas, lat, lon, jarak_km, durasi_menit, vark_json,
    vark_v, vark_a, vark_r, vark_k, vark_profile, vark_dominant,
    consent_at, instrument_version, created_at, updated_at,
    duration_seconds, user_agent
) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
ON CONFLICT(nim) DO UPDATE SET
    nama=excluded.nama,
    prodi=excluded.prodi,
    angkatan=excluded.angkatan,
    semester=excluded.semester,
    ipk=excluded.ipk,
    sks=excluded.sks,
    beasiswa=excluded.beasiswa,
    aktivitas=excluded.aktivitas,
    lat=excluded.lat,
    lon=excluded.lon,
    jarak_km=excluded.jarak_km,
    durasi_menit=excluded.durasi_menit,
    vark_json=excluded.vark_json,
    vark_v=excluded.vark_v,
    vark_a=excluded.vark_a,
    vark_r=excluded.vark_r,
    vark_k=excluded.vark_k,
    vark_profile=excluded.vark_profile,
    vark_dominant=excluded.vark_dominant,
    duration_seconds=excluded.duration_seconds,
    user_agent=excluded.user_agent,
    updated_at=excluded.updated_at
"""

_CONN = None
_LOCK = threading.Lock()


def now_iso() -> str:
    return datetime.now(WIB).isoformat(timespec="seconds")


def backend() -> str:
    return "turso" if _turso_cfg() else "sqlite"


# ---------------------------------------------------------------- Turso HTTP
def _turso_cfg():
    try:
        cfg = st.secrets.get("turso")
    except Exception:
        return None
    if not cfg:
        return None
    url, token = cfg.get("url"), cfg.get("token")
    if not url or not token:
        return None
    url = str(url).strip().rstrip("/")
    # Dashboard Turso menampilkan URL `libsql://...`; endpoint HTTP-nya https.
    if url.startswith("libsql://"):
        url = "https://" + url[len("libsql://"):]
    return url + "/v2/pipeline", str(token).strip()


def _val(value):
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "integer", "value": "1" if value else "0"}
    if isinstance(value, int):
        return {"type": "integer", "value": str(value)}
    if isinstance(value, float):
        # Hrana: float dikirim sebagai angka JSON, integer sebagai string.
        return {"type": "float", "value": value}
    return {"type": "text", "value": str(value)}


def _cell(cell):
    kind = cell.get("type")
    if kind in (None, "null"):
        return None
    if kind == "integer":
        return int(cell["value"])
    if kind == "float":
        return float(cell["value"])
    if kind == "blob":
        return base64.b64decode(cell["base64"])
    return cell.get("value")


def _turso_execute(sql, params=()):
    import requests

    url, token = _turso_cfg()
    body = {
        "requests": [
            {"type": "execute", "stmt": {"sql": sql, "args": [_val(p) for p in params]}},
            {"type": "close"},
        ]
    }
    resp = requests.post(
        url, json=body, timeout=15,
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    first = resp.json()["results"][0]
    if first.get("type") != "ok":
        raise RuntimeError(first.get("error", {}).get("message", "Turso error"))
    result = first["response"]["result"]
    cols = [c["name"] for c in result.get("cols", [])]
    rows = [
        {name: _cell(cell) for name, cell in zip(cols, row)}
        for row in result.get("rows", [])
    ]
    return {
        "rows": rows,
        "affected": int(result.get("affected_row_count") or 0),
        "lastrowid": result.get("last_insert_rowid"),
    }


# ---------------------------------------------------------------- SQLite lokal
def _sqlite_conn():
    global _CONN
    if _CONN is None:
        SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
        _CONN = sqlite3.connect(str(SQLITE_PATH), check_same_thread=False, timeout=10)
        _CONN.row_factory = sqlite3.Row
        _CONN.execute("PRAGMA journal_mode=WAL")
        _CONN.execute("PRAGMA busy_timeout=5000")
    return _CONN


def _sqlite_execute(sql, params=()):
    conn = _sqlite_conn()
    with _LOCK:
        cur = conn.execute(sql, tuple(params))
        rows = [dict(r) for r in cur.fetchall()] if cur.description else []
        conn.commit()
        return {"rows": rows, "affected": cur.rowcount, "lastrowid": cur.lastrowid}


# ---------------------------------------------------------------- API publik
def execute(sql, params=()):
    if _turso_cfg():
        return _turso_execute(sql, params)
    return _sqlite_execute(sql, params)


def read_rows(sql, params=()):
    return execute(sql, params)["rows"]


def read_df(sql, params=()):
    return pd.DataFrame(read_rows(sql, params))


@st.cache_resource(show_spinner=False)
def _init_schema():
    for ddl in SCHEMA:
        execute(ddl)
    return True


def init() -> bool:
    """Buat skema bila belum ada. Tidak pernah melempar error ke UI."""
    global LAST_ERROR
    try:
        _init_schema()
        LAST_ERROR = None
        return True
    except Exception as exc:  # pragma: no cover - bergantung jaringan
        LAST_ERROR = str(exc)
        return False


def _user_agent() -> str:
    try:
        return (st.context.headers.get("User-Agent") or "")[:250]
    except Exception:
        return ""


def ensure_session() -> str:
    """ID sesi acak (bukan IP/fingerprint), dicatat sekali per kunjungan."""
    sid = st.session_state.get("session_id")
    if sid:
        return sid
    sid = uuid.uuid4().hex
    st.session_state.session_id = sid
    ts = now_iso()
    global LAST_ERROR
    try:
        execute(
            "INSERT INTO sessions (id, first_seen, last_seen, role, user_agent) VALUES (?,?,?,?,?)",
            (sid, ts, ts, st.session_state.get("nav_role"), _user_agent()),
        )
        mode = "form" if st.query_params.get("form") == "1" else "app"
        execute(
            "INSERT INTO events (session_id, ts, kind, step, payload) VALUES (?,?,?,?,?)",
            (sid, ts, "app_open", None, json.dumps({"mode": mode})),
        )
    except Exception as exc:
        LAST_ERROR = str(exc)
    return sid


def log_event(kind: str, step: int | None = None, payload: dict | None = None) -> None:
    sid = ensure_session()
    execute(
        "INSERT INTO events (session_id, ts, kind, step, payload) VALUES (?,?,?,?,?)",
        (sid, now_iso(), kind, step, json.dumps(payload or {}, ensure_ascii=False)),
    )


def log_run(run: dict) -> None:
    """Jejak satu eksekusi prediksi portal (reproduksibilitas)."""
    sid = ensure_session()
    execute(
        "INSERT INTO runs (session_id, ts, ipk, semester, sks, beasiswa, aktivitas,"
        " jarak_km, durasi_menit, vark_json, vark_dominant, prediction, prob)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            sid, now_iso(),
            run.get("ipk"), run.get("semester"), run.get("sks"),
            1 if run.get("beasiswa") else 0,
            run.get("aktivitas"), run.get("jarak_km"), run.get("durasi_menit"),
            json.dumps(run.get("scores", {}), ensure_ascii=False),
            run.get("dominant"), run.get("prediction"), run.get("prob"),
        ),
    )


def save_response(rec: dict) -> str:
    """Simpan/perbarui satu responden (UNIQUE nim). Mengembalikan kode tetap."""
    ts = now_iso()
    kode = rec.get("kode_responden") or ("RSP-" + uuid.uuid4().hex[:8])
    execute(
        UPSERT_RESPONSE,
        (
            rec["nim"], rec["nama"], kode, rec.get("prodi"), rec.get("angkatan"),
            rec.get("semester"), rec.get("ipk"), rec.get("sks"),
            1 if rec.get("beasiswa") else 0, rec.get("aktivitas"),
            rec.get("lat"), rec.get("lon"), rec.get("jarak_km"),
            rec.get("durasi_menit"), json.dumps(rec.get("answers", {}), ensure_ascii=False),
            rec.get("vark_v"), rec.get("vark_a"), rec.get("vark_r"), rec.get("vark_k"),
            rec.get("vark_profile"), rec.get("vark_dominant"),
            ts, rec.get("instrument_version", ""), ts, ts,
            rec.get("duration_seconds"), _user_agent(),
        ),
    )
    rows = read_rows("SELECT kode_responden FROM responses WHERE nim = ?", (rec["nim"],))
    return rows[0]["kode_responden"] if rows else kode
