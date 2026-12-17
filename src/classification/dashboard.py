"""Optional loopback-only dashboard with saved-model CSV inference."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
import mimetypes
import webbrowser
import pandas as pd

from src.classification.classification import predict_classification, PROJECT_ROOT
from src.classification.reporting import selected


class Dashboard(BaseHTTPRequestHandler):
    def send_bytes(self, body, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        asset = self.path[1:] or "index.html"
        if asset not in {"index.html", "style.css", "app.js", "results.js"}:
            return self.send_error(404)
        path = PROJECT_ROOT / "gui" / asset
        if not path.is_file():
            return self.send_error(404)
        self.send_bytes(path.read_bytes(), mimetypes.guess_type(asset)[0])

    def do_POST(self):
        if self.path != "/predict" or self.headers.get("Origin") != self.server.url:
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 100000:
                return self.send_error(413)
            data = pd.read_csv(BytesIO(self.rfile.read(size)), compression=None)
            if not 1 <= len(data) <= 100:
                return self.send_error(400)
            choice = selected()
            result = predict_classification(data, choice["model"], choice["variant"])
            self.send_bytes(result.to_json(orient="records").encode(), "application/json")
        except (ValueError, FileNotFoundError, TypeError, pd.errors.ParserError):
            self.send_error(400, "Check the CSV and trained artifacts")


def serve():
    with HTTPServer(("127.0.0.1", 0), Dashboard) as server:
        server.url = f"http://127.0.0.1:{server.server_port}"
        print(server.url, flush=True)
        webbrowser.open_new_tab(server.url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
