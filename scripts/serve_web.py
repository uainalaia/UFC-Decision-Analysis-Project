"""Local equivalent of the stateless Vercel routes for development."""

import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api.index import handler


class LocalHandler(handler, SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/"):
            return handler.do_GET(self)
        return SimpleHTTPRequestHandler.do_GET(self)


if __name__ == "__main__":
    os.chdir(ROOT / "public")
    ThreadingHTTPServer(("127.0.0.1", 8510), LocalHandler).serve_forever()
