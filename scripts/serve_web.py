"""Local equivalent of the stateless Vercel routes for development."""

import argparse
import sys
import webbrowser
from functools import partial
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8510, help="Local port (0 chooses an available port)")
    parser.add_argument("--open", action="store_true", help="Open the app in the default browser")
    args = parser.parse_args()
    public = ROOT / "public"
    if not (public / "index.html").is_file():
        parser.exit(1, "Prepara la web primero con python scripts/prepare_web.py.\n")
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(LocalHandler, directory=public))
    except OSError as error:
        parser.exit(1, f"No se pudo abrir el puerto local {args.port}. Prueba con --port 0. ({error})\n")
    with server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"MMA Decision Lab: {url}", flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
