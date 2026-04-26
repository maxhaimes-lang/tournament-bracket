#!/usr/bin/env python3
"""
Tournament Bracket App — zero-dependency Python server.
Run:  python3 server.py
Then: http://localhost:3000       (bracket page)
      http://localhost:3000/admin (admin panel)
"""

import http.server
import json
import os
import uuid
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", 3000))
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")


def read_json(filename):
    with open(os.path.join(DATA_DIR, filename), "r") as f:
        return json.load(f)


def write_json(filename, data):
    with open(os.path.join(DATA_DIR, filename), "w") as f:
        json.dump(data, f, indent=2)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    # ── Routing ─────────────────────────────────────────────────
    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            self._serve_file("index.html")
        elif path == "/admin":
            self._serve_file("admin.html")
        elif path == "/api/teams":
            self._json_response(read_json("teams.json"))
        elif path == "/api/results":
            self._json_response(read_json("results.json"))
        elif path == "/api/submissions":
            self._json_response(read_json("submissions.json"))
        elif path == "/api/settings":
            self._json_response(read_json("settings.json"))
        else:
            super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._read_body()

        if path == "/api/submissions":
            subs = read_json("submissions.json")
            entry = {
                "id": str(uuid.uuid4()),
                "name": body.get("name", "Anonymous"),
                "picks": body.get("picks", {}),
                "tiebreaker": body.get("tiebreaker"),
                "timestamp": self._now(),
            }
            subs.append(entry)
            write_json("submissions.json", subs)
            self._json_response({"success": True, "id": entry["id"]})
        else:
            self._json_response({"error": "Not found"}, 404)

    def do_PUT(self):
        path = urlparse(self.path).path
        body = self._read_body()

        if path == "/api/teams":
            write_json("teams.json", body)
            self._json_response({"success": True})
        elif path == "/api/results":
            write_json("results.json", body)
            self._json_response({"success": True})
        elif path == "/api/settings":
            write_json("settings.json", body)
            self._json_response({"success": True})
        else:
            self._json_response({"error": "Not found"}, 404)

    def do_DELETE(self):
        path = urlparse(self.path).path
        if path.startswith("/api/submissions/"):
            sub_id = path.split("/")[-1]
            subs = read_json("submissions.json")
            subs = [s for s in subs if s["id"] != sub_id]
            write_json("submissions.json", subs)
            self._json_response({"success": True})
        else:
            self._json_response({"error": "Not found"}, 404)

    # ── Helpers ─────────────────────────────────────────────────
    def _serve_file(self, filename):
        filepath = os.path.join(PUBLIC_DIR, filename)
        with open(filepath, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        return json.loads(raw) if raw else {}

    def _json_response(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _now(self):
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()

    # Suppress per-request logging noise
    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = http.server.HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"\n🏆 Tournament Bracket App running at http://localhost:{PORT}")
    print(f"   Bracket page:  http://localhost:{PORT}/")
    print(f"   Admin panel:   http://localhost:{PORT}/admin\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()
