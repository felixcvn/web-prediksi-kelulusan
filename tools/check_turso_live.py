"""Uji koneksi Turso nyata (butuh blok [turso] di .streamlit/secrets.toml).

Jalankan:  python tools/check_turso_live.py
Membuat skema, menulis tipe float/int/text, menguji upsert NIM, lalu
menghapus semua data uji. Tabel penelitian tidak ditinggalkan kotor.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db  # noqa: E402

NIM_UJI = "999999999999"

assert db.backend() == "turso", "blok [turso] belum ada / belum lengkap di .streamlit/secrets.toml"
assert db.init(), db.LAST_ERROR

tables = {r["name"] for r in db.read_rows("SELECT name FROM sqlite_master WHERE type = 'table'")}
assert {"sessions", "events", "runs", "responses"} <= tables, tables

# --- tipe data lewat pipeline (float wajib angka JSON, integer string) ---
db.execute("DROP TABLE IF EXISTS _selftest")
db.execute("CREATE TABLE _selftest(id INTEGER PRIMARY KEY, f REAL, i INTEGER, s TEXT)")
db.execute("INSERT INTO _selftest(f, i, s) VALUES (?,?,?)", (3.25, 7, "halo"))
row = db.read_rows("SELECT f, i, s FROM _selftest")[0]
assert (row["f"], row["i"], row["s"]) == (3.25, 7, "halo"), row
db.execute("DROP TABLE _selftest")

# --- upsert responses nyata, dibersihkan setelahnya ---
db.execute("DELETE FROM responses WHERE nim = ?", (NIM_UJI,))
rec = {
    "nim": NIM_UJI, "nama": "Cek Turso", "prodi": "Informatika",
    "angkatan": 2022, "semester": 6, "ipk": 3.21, "sks": 96, "beasiswa": False,
    "aktivitas": "Ringan (< 10 jam/minggu)", "lat": -8.16, "lon": 113.71,
    "jarak_km": 4.1, "durasi_menit": 6.4, "answers": {"0": "Aural"},
    "vark_v": 5, "vark_a": 4, "vark_r": 4, "vark_k": 3,
    "vark_profile": "Trimodal (V+A+R)", "vark_dominant": "Visual",
    "instrument_version": "cek", "duration_seconds": 42,
}
kode1 = db.save_response(rec)
kode2 = db.save_response({**rec, "nama": "Cek Turso 2", "ipk": 3.5})
rows = db.read_rows("SELECT nama, ipk, kode_responden FROM responses WHERE nim = ?", (NIM_UJI,))
assert len(rows) == 1, rows
assert kode1 == kode2 == rows[0]["kode_responden"], (kode1, kode2, rows)
assert rows[0]["nama"] == "Cek Turso 2" and rows[0]["ipk"] == 3.5, rows
db.execute("DELETE FROM responses WHERE nim = ?", (NIM_UJI,))

print("check_turso_live OK | backend:", db.backend(), "| tabel:", sorted(tables))
