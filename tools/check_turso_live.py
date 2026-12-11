"""Uji koneksi Turso nyata (butuh blok [turso] di .streamlit/secrets.toml).

Jalankan:  python tools/check_turso_live.py
Membuat tabel sementara _selftest, menulis 1 baris, membacanya, lalu menghapus.
Tidak menyentuh tabel sessions/events/runs/responses.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db  # noqa: E402

assert db.backend() == "turso", "blok [turso] belum ada / belum lengkap di .streamlit/secrets.toml"
assert db.init(), db.LAST_ERROR

db.execute("DROP TABLE IF EXISTS _selftest")
db.execute("CREATE TABLE _selftest(id INTEGER PRIMARY KEY, catatan TEXT)")
db.execute("INSERT INTO _selftest(catatan) VALUES (?)", ("halo",))
assert db.read_rows("SELECT catatan FROM _selftest")[0]["catatan"] == "halo"
db.execute("DROP TABLE _selftest")

tables = {r["name"] for r in db.read_rows("SELECT name FROM sqlite_master WHERE type = 'table'")}
assert {"sessions", "events", "runs", "responses"} <= tables, tables

print("check_turso_live OK | backend:", db.backend(), "| tabel:", sorted(tables))
