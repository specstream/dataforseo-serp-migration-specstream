"""A local stand-in for the DataForSEO route on api.specstream.ai, so the tests run offline and spend nothing.

It answers the replies in fixtures/, in DataForSEO's shape: an error inside HTTP 200 with tasks null, a task that
failed inside a call that did not, an item with an empty title, and a search with no items."""
from __future__ import annotations

import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class Handler(BaseHTTPRequestHandler):
    seen: list[dict] = []

    def log_message(self, *args):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        auth = self.headers.get("Authorization") or ""
        password = base64.b64decode(auth[6:]).decode().partition(":")[2] if auth.startswith("Basic ") else ""
        tasks = json.loads(raw) if raw.strip() else None
        Handler.seen.append({"path": self.path, "tasks": tasks, "password": password})
        if not self.path.startswith("/v3/serp/google/organic/live/"):
            return self.send(404, {"status_code": 40400, "status_message": "Not Found.", "tasks": None})
        if not password:
            return self.send(401, fixture("unauthorized"))
        if not tasks:
            return self.send(200, fixture("post_data_empty"))
        keyword = tasks[0].get("keyword") or ""
        if not keyword:
            return self.send(200, fixture("task_error"))
        return self.send(200, fixture("empty" if keyword == "nothing at all" else "ok"))

    def send(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def start() -> tuple[ThreadingHTTPServer, str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"
