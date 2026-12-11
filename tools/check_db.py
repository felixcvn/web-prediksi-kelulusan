"""Cek cepat lapisan penyimpanan tanpa Streamlit.

Jalankan:  python tools/check_db.py
Memakai SQLite sementara, tidak menyentuh data/ews.sqlite3.
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db  # noqa: E402

# --- encoding parameter/decoding sel (dipakai jalur Turso HTTP) ---
assert db._val(None) == {"type": "null"}
assert db._val(True) == {"type": "integer", "value": "1"}
assert db._val(7) == {"type": "integer", "value": "7"}
assert db._val(1.5) == {"type": "float", "value": 1.5}
assert db._val("V") == {"type": "text", "value": "V"}

assert db._cell({"type": "null"}) is None
assert db._cell({"type": "integer", "value": "42"}) == 42
assert db._cell({"type": "float", "value": "1.5"}) == 1.5
assert db._cell({"type": "text", "value": "V"}) == "V"

# Paksa backend SQLite: tanpa ini, bila [turso] ada di secrets, tes akan
# menulis ke database penelitian sungguhan.
db._turso_cfg = lambda: None

# --- skema + upsert + log pada SQLite sementara ---
db.SQLITE_PATH = Path(tempfile.mkdtemp()) / "check.sqlite3"
db._CONN = None
assert db.backend() == "sqlite"
assert db.init(), db.LAST_ERROR
assert {"sessions", "events", "runs", "responses"} <= {
    r["name"] for r in db.read_rows("SELECT name FROM sqlite_master WHERE type='table'")
}

rec = {
    "nim": "212410101999", "nama": "Cek", "prodi": "Informatika",
    "angkatan": 2022, "semester": 6, "ipk": 3.3, "sks": 95, "beasiswa": False,
    "aktivitas": "Ringan (< 10 jam/minggu)", "lat": -8.16, "lon": 113.71,
    "jarak_km": 3.0, "durasi_menit": 10.0, "answers": {"0": "Visual"},
    "vark_v": 1, "vark_a": 0, "vark_r": 0, "vark_k": 0,
    "vark_profile": "Unimodal (V)", "vark_dominant": "Visual",
    "instrument_version": "cek", "duration_seconds": 30,
}
kode = db.save_response(rec)
kode2 = db.save_response({**rec, "nama": "Cek 2"})
assert kode == kode2, "kode responden harus stabil saat NIM sama diirim ulang"
rows = db.read_rows("SELECT nama FROM responses WHERE nim = ?", (rec["nim"],))
assert len(rows) == 1 and rows[0]["nama"] == "Cek 2", rows

db.log_event("cek", step=1, payload={"ok": True})
assert db.read_rows("SELECT kind FROM events ORDER BY id DESC LIMIT 1")[0]["kind"] == "cek"

db.log_run({
    "ipk": 3.0, "semester": 6, "sks": 90, "beasiswa": False,
    "aktivitas": "Ringan (< 10 jam/minggu)", "jarak_km": 3.0, "durasi_menit": 10.0,
    "scores": {"Visual": 1, "Aural": 0}, "dominant": "Visual",
    "prediction": "Safe", "prob": 0.2,
})
assert db.read_rows("SELECT COUNT(*) AS n FROM runs")[0]["n"] == 1

print("check_db OK")
