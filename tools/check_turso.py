"""Uji jalur Turso (SQL over HTTP) terhadap server tiruan lokal.

Tidak butuh akun Turso: stub ini meniru bentuk request/response /v2/pipeline
agar parsing payload & decoding sel tervalidasi.

Jalankan:  python tools/check_turso.py
"""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db  # noqa: E402

SEEN = []


class Stub(BaseHTTPRequestHandler):
    def do_POST(self):
        assert self.path == "/v2/pipeline"
        assert self.headers["Authorization"] == "Bearer tok"
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN.append(body)
        stmt = body["requests"][0]["stmt"]
        payload = {
            "results": [
                {
                    "type": "ok",
                    "response": {
                        "type": "execute",
                        "result": {
                            "cols": [{"name": "nim"}, {"name": "ipk"}, {"name": "catatan"}],
                            "rows": [[
                                {"type": "text", "value": "212410101099"},
                                {"type": "float", "value": "3.2"},
                                {"type": "null"},
                            ]],
                            "affected_row_count": 1,
                            "last_insert_rowid": 7,
                        },
                    },
                },
                {"type": "ok", "response": {"type": "close"}},
            ]
        }
        raw = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


srv = HTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]

db._turso_cfg = lambda: (f"http://127.0.0.1:{port}/v2/pipeline", "tok")
assert db.backend() == "turso"

out = db.execute("SELECT nim, ipk FROM responses WHERE nim = ?", ("212410101099",))
assert out["rows"] == [{"nim": "212410101099", "ipk": 3.2, "catatan": None}], out
assert out["affected"] == 1 and out["lastrowid"] == 7

args = SEEN[0]["requests"][0]["stmt"]["args"]
assert args == [{"type": "text", "value": "212410101099"}], args
assert SEEN[0]["requests"][-1] == {"type": "close"}
assert "?" in SEEN[0]["requests"][0]["stmt"]["sql"]

srv.shutdown()
print("check_turso OK")
