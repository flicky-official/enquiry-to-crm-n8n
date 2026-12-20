"""Tiny mock CRM. Python stdlib only. In-memory storage, fake data only."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

PEOPLE = []


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/people":
            return self._send(404, {"error": "not found"})
        email = parse_qs(url.query).get("email", [None])[0]
        found = [p for p in PEOPLE if email is None or p.get("email", "").lower() == email.lower()]
        self._send(200, {"data": found})

    def do_POST(self):
        if urlparse(self.path).path != "/people":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            person = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(person, dict) or not person.get("email"):
                raise ValueError("email required")
        except ValueError as exc:
            return self._send(400, {"error": str(exc)})
        person["id"] = len(PEOPLE) + 1
        PEOPLE.append(person)
        self._send(201, person)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "3000"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
