import json
import mimetypes
import os
import urllib.parse
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
STORAGE_DIR = BASE_DIR / "storage"
DATA_FILE = STORAGE_DIR / "data.json"
PORT = int(os.environ.get("PORT", 3000))

jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html"]),
)


def load_messages() -> dict:
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8")) or {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_message(payload: dict) -> None:
    STORAGE_DIR.mkdir(exist_ok=True)
    messages = load_messages()
    messages[str(datetime.now())] = payload
    DATA_FILE.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2), encoding="utf-8"
    )


class HttpHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urllib.parse.urlparse(self.path)
        match route.path:
            case "/":
                self.send_html("index.html")
            case "/message" | "/message.html":
                self.send_html("message.html")
            case "/read":
                self.send_rendered("read.html", messages=load_messages())
            case _:
                self.send_static(route.path)

    def do_POST(self):
        route = urllib.parse.urlparse(self.path)
        if route.path != "/message":
            self.send_html("error.html", 404)
            return

        size = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(size)
        # байт-рядок -> словник
        fields = urllib.parse.parse_qs(data.decode("utf-8"), keep_blank_values=True)
        payload = {
            "username": fields.get("username", [""])[0],
            "message": fields.get("message", [""])[0],
        }
        save_message(payload)

        self.send_response(302)
        self.send_header("Location", "/read")
        self.end_headers()

    def send_html(self, filename: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((TEMPLATES_DIR / filename).read_bytes())

    def send_rendered(self, filename: str, status: int = 200, **context):
        body = jinja_env.get_template(filename).render(**context).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_static(self, url_path: str):
        file_path = (STATIC_DIR / url_path.removeprefix("/static/")).resolve()
        if not (
            url_path.startswith("/static/")
            and file_path.is_relative_to(STATIC_DIR.resolve())
            and file_path.is_file()
        ):
            self.send_html("error.html", 404)
            return

        mime_type, _ = mimetypes.guess_type(file_path)
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(server_class=HTTPServer, handler_class=HttpHandler):
    http = server_class(("0.0.0.0", PORT), handler_class)
    print(f"Server started on http://localhost:{PORT}")
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        http.server_close()


if __name__ == "__main__":
    run()
