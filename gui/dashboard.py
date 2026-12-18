"""Loopback-only dashboard server with saved-model inference.

The server is deliberately bound to 127.0.0.1 and only serves files from the
project's ``gui/`` and ``outputs/`` folders.  Predictions always load saved
pipelines through ``predict_classification`` / ``predict_regression``; no model
is fitted while serving requests.
"""

from __future__ import annotations

import json
import mimetypes
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import pandas as pd

from src.classification.classification import predict_classification, PROJECT_ROOT
from src.classification.reporting import selected
from src.dashboard_data import build_snapshot, write_snapshot
from src.regression.regression import (
    get_artifact_path as regression_artifact_path,
    predict_regression,
)

ASSETS = {"index.html", "style.css", "app.js", "results.js"}
MAX_BODY = 100_000
MAX_ROWS = 100
ALLOWED_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg"}


class Dashboard(BaseHTTPRequestHandler):
    def send_bytes(self, body: bytes, mime: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: object, status: int = 200) -> None:
        self.send_bytes(
            json.dumps(payload).encode("utf-8"),
            "application/json; charset=utf-8",
            status=status,
        )

    def send_error_json(self, message: str, status: int = 400) -> None:
        self.send_json({"error": message}, status=status)

    def do_GET(self) -> None:
        path = unquote(urlparse(self.path).path)
        if path == "/api/dashboard":
            return self.send_json(build_snapshot())

        if path.startswith("/outputs/"):
            target = (PROJECT_ROOT / path.lstrip("/")).resolve()
            outputs_root = (PROJECT_ROOT / "outputs").resolve()
            if (
                outputs_root not in target.parents
                or target.suffix.lower() not in ALLOWED_IMAGE_SUFFIXES
                or not target.is_file()
            ):
                return self.send_error(404)
            mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            return self.send_bytes(target.read_bytes(), mime)

        asset = path.lstrip("/") or "index.html"
        if asset not in ASSETS:
            return self.send_error(404)
        target = PROJECT_ROOT / "gui" / asset
        if not target.is_file():
            return self.send_error(404)
        mime = mimetypes.guess_type(asset)[0] or "application/octet-stream"
        self.send_bytes(target.read_bytes(), mime)

    def do_POST(self) -> None:
        if self.headers.get("Origin") != self.server.url:
            return self.send_error_json("Origin not allowed", 403)
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        query = parse_qs(parsed_url.query)
        if path not in {
            "/predict",
            "/api/predict/classification",
            "/api/predict/regression",
            "/api/predict/testcases",
            "/api/predict/testcases/csv",
        }:
            return self.send_error_json("Unknown prediction endpoint", 404)

        try:
            size = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self.send_error_json("Invalid Content-Length", 400)
        if not 0 < size <= MAX_BODY:
            return self.send_error_json("Request body is empty or too large", 413)
        body = self.rfile.read(size)

        if path in {"/predict", "/api/predict/testcases/csv"}:
            try:
                data = pd.read_csv(BytesIO(body), compression=None)
                if not 1 <= len(data) <= MAX_ROWS:
                    return self.send_error_json("Expected 1 to 100 bookings", 400)
                if path == "/predict":
                    choice = selected()
                    result = predict_classification(
                        data, choice["model"], choice["variant"]
                    )
                    return self.send_json(json.loads(result.to_json(orient="records")))
                return self._predict_testcases_rows(
                    data,
                    query.get("reg_model", ["linear_regression"])[0],
                    query.get("reg_variant", ["tuned"])[0],
                    query.get("cls_model", [None])[0],
                    query.get("cls_variant", [None])[0],
                )
            except (
                ValueError,
                FileNotFoundError,
                TypeError,
                KeyError,
                pd.errors.ParserError,
                pd.errors.EmptyDataError,
            ) as error:
                return self.send_error_json(str(error), 400)

        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self.send_error_json("Expected a JSON request body", 400)
        if not isinstance(payload, dict):
            return self.send_error_json("Expected a JSON object", 400)

        if path == "/api/predict/classification":
            return self._predict_classification(payload)
        if path == "/api/predict/testcases":
            return self._predict_testcases(payload)
        return self._predict_regression(payload)

    def _predict_classification(self, payload: dict) -> None:
        rows = payload.get("rows")
        if rows is None and isinstance(payload.get("booking"), dict):
            rows = [payload["booking"]]
        if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_ROWS:
            return self.send_error_json("Expected 'rows' with 1 to 100 bookings", 400)
        if not all(isinstance(row, dict) for row in rows):
            return self.send_error_json("Each booking must be an object", 400)
        try:
            model = payload.get("model")
            variant = payload.get("variant")
            if not model or not variant:
                choice = selected()
                model = model or choice["model"]
                variant = variant or choice["variant"]
            data = pd.DataFrame(rows)
            result = predict_classification(data, model, variant)
            return self.send_json(
                {
                    "model": model,
                    "variant": variant,
                    "predictions": json.loads(result.to_json(orient="records")),
                }
            )
        except (ValueError, FileNotFoundError, TypeError, KeyError) as error:
            return self.send_error_json(str(error), 400)

    def _predict_regression(self, payload: dict) -> None:
        booking = payload.get("booking")
        if not isinstance(booking, dict):
            return self.send_error_json("Expected a 'booking' object", 400)
        model = payload.get("model") or "linear_regression"
        variant = payload.get("variant") or "tuned"
        if not regression_artifact_path(model, variant).exists():
            return self.send_error_json(
                f"Saved regression artifact not found for {model}/{variant}. "
                f"Train it first with `python main.py tune --task regression --model {model}` "
                "or choose another model/variant.",
                400,
            )
        try:
            data = pd.DataFrame([booking])
            predictions = predict_regression(data, model, variant)
            return self.send_json(
                {
                    "model": model,
                    "variant": variant,
                    "predictions": [float(value) for value in predictions],
                }
            )
        except (ValueError, FileNotFoundError, TypeError, KeyError) as error:
            return self.send_error_json(str(error), 400)

    def _predict_testcases(self, payload: dict) -> None:
        rows = payload.get("rows")
        if rows is None and isinstance(payload.get("booking"), dict):
            rows = [payload["booking"]]
        if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_ROWS:
            return self.send_error_json("Expected 'rows' with 1 to 100 bookings", 400)
        if not all(isinstance(row, dict) for row in rows):
            return self.send_error_json("Each booking must be an object", 400)
        regression = payload.get("regression") if isinstance(payload.get("regression"), dict) else {}
        classification = (
            payload.get("classification")
            if isinstance(payload.get("classification"), dict)
            else {}
        )
        return self._predict_testcases_rows(
            pd.DataFrame(rows),
            regression.get("model") or payload.get("regression_model") or "linear_regression",
            regression.get("variant") or payload.get("regression_variant") or "tuned",
            classification.get("model") or payload.get("classification_model"),
            classification.get("variant") or payload.get("classification_variant"),
        )

    def _predict_testcases_rows(
        self,
        data: pd.DataFrame,
        reg_model: str,
        reg_variant: str,
        cls_model: str | None = None,
        cls_variant: str | None = None,
    ) -> None:
        try:
            if not cls_model or not cls_variant:
                choice = selected()
                cls_model = cls_model or choice["model"]
                cls_variant = cls_variant or choice["variant"]
            if not regression_artifact_path(reg_model, reg_variant).exists():
                return self.send_error_json(
                    f"Saved regression artifact not found for {reg_model}/{reg_variant}. "
                    f"Train it first with `python main.py tune --task regression --model {reg_model}` "
                    "or choose another model/variant.",
                    400,
                )
            reg_predictions = predict_regression(data, reg_model, reg_variant)
            cls_result = predict_classification(data, cls_model, cls_variant)
            cls_records = json.loads(cls_result.to_json(orient="records"))
            rows = [
                {
                    "row": index,
                    "ADR": float(adr),
                    "IsCanceled": cls_row.get("IsCanceled"),
                    "CancellationProbability": cls_row.get("CancellationProbability"),
                    "Prediction": cls_row.get("Prediction"),
                }
                for index, (adr, cls_row) in enumerate(
                    zip(reg_predictions, cls_records), start=1
                )
            ]
            return self.send_json(
                {
                    "regression": {
                        "model": reg_model,
                        "variant": reg_variant,
                        "predictions": [float(value) for value in reg_predictions],
                    },
                    "classification": {
                        "model": cls_model,
                        "variant": cls_variant,
                        "predictions": cls_records,
                    },
                    "rows": rows,
                }
            )
        except (ValueError, FileNotFoundError, TypeError, KeyError) as error:
            return self.send_error_json(str(error), 400)


def serve() -> None:
    # Refresh the offline snapshot too, so closing the server still leaves the
    # file-based dashboard showing the latest committed outputs.
    write_snapshot()
    with HTTPServer(("127.0.0.1", 0), Dashboard) as server:
        server.url = f"http://127.0.0.1:{server.server_port}"
        print(server.url, flush=True)
        webbrowser.open_new_tab(server.url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
