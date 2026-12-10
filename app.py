"""GET /jobs?city=Pune&q=analyst[&fresher=false] -> JSON list, newest first. Stdlib only.

Run: python app.py   (PORT env var, default 8000)
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

JOBS = load()

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.rstrip("/") == "":
            return self._send(200, {"ok": True, "try": "/jobs?city=Pune&q=analyst"})
        if url.path.rstrip("/") != "/jobs":
            return self._send(404, {"error": "not found"})
        qs = {k: v[-1] for k, v in parse_qs(url.query).items()}
        fresher_only = qs.get("fresher", "true").lower() not in ("false", "0", "no")
        self._send(200, search(JOBS, city=qs.get("city"), role_contains=qs.get("q"), fresher_only=fresher_only))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://0.0.0.0:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
