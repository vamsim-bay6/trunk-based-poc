"""Tiny HTTP service used to demo trunk-based CI/CD. No dependencies."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = os.getenv("APP_VERSION", "dev")  # set to the commit SHA at build time
ENVIRONMENT = os.getenv("APP_ENV", "local")


def greeting(name: str = "world") -> str:
    return f"Hello, {name}!"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            body = {"status": "ok"}
        elif self.path == "/version":
            body = {"version": VERSION, "environment": ENVIRONMENT}
        else:
            body = {"message": greeting()}
        payload = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
