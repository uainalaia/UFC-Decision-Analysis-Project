"""Stateless web adapter around the audited Python decision engine."""

# ruff: noqa: E402

import json
import logging
import sys
from functools import lru_cache
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np

from api.web_reports import export_bundle, html_report
from mma_decision_lab.analysis import analyze
from mma_decision_lab.config import REFERENCES
from mma_decision_lab.data import load_dataset
from mma_decision_lab.decision import POLICIES
from mma_decision_lab.features import build_fighter_profile, long_history, matchup_features
from mma_decision_lab.persistence import load_numeric_model
from mma_decision_lab.reporting import clean, export_json, safe_csv
from mma_decision_lab.schemas import AnalysisContext, ScenarioConfig

RESEARCH = ROOT / "web/research"
PACKAGES = ("numpy", "pandas", "scipy", "pydantic")


@lru_cache(maxsize=1)
def resources():
    dataset = load_dataset(RESEARCH)
    path = RESEARCH / "models/baseline.json"
    model, bootstraps = load_numeric_model(path)
    saved = json.loads(path.read_text(encoding="utf-8"))
    # Inference uses the exact persisted numeric model; no training or sklearn is needed.
    baseline = SimpleNamespace(
        evaluation=saved["evaluation"],
        explain=model.explain,
        predict=lambda x: float(model.predict_proba(np.asarray(x).reshape(1, -1))[0, 1]),
        predict_draws=lambda x: np.array(
            [m.predict_proba(np.asarray(x).reshape(1, -1))[0, 1] for m in bootstraps]
        ),
    )
    return dataset, baseline


def evidence(payload):
    dataset, baseline = resources()
    context = AnalysisContext(**payload["context"])
    history = long_history(dataset)
    profiles = [
        build_fighter_profile(dataset, fid, context.reference_date, history)
        for fid in (context.fighter_a_id, context.fighter_b_id)
    ]
    historical_available = str(context.reference_date) == baseline.evaluation["reference_date"] and all(
        profile["sufficient_history"] and profile["last_division"] == context.weight_class
        for profile in profiles
    )
    manual = payload.get("manual_probability")
    x = matchup_features(*profiles) if manual is None and historical_available else None
    return {
        "profiles": profiles,
        "historical_available": historical_available,
        "baseline_probability": baseline.predict(x) if x is not None else manual,
        "baseline_trace": baseline.explain(x) if x is not None else None,
    }


def metadata():
    dataset, baseline = resources()
    names = dataset.fighters.set_index("fighter_id").fighter_name.to_dict()
    first = next(k for k, v in names.items() if v == "Khabib Nurmagomedov")
    second = next(k for k, v in names.items() if v == "Conor McGregor")
    return clean(
        {
            "fighters": [
                {"id": k, "name": v} for k, v in sorted(names.items(), key=lambda x: x[1])
            ],
            "context": {
                "fighter_a_id": first,
                "fighter_b_id": second,
                "reference_date": baseline.evaluation["reference_date"],
                "weight_class": "Lightweight",
                "scheduled_rounds": 5,
                "draws": 5000,
                "seed": 422,
            },
            "policies": [p.model_dump() for p in POLICIES],
            "evaluation": baseline.evaluation,
            "quality": dataset.quality,
            "snapshot": dataset.manifest,
            "references": REFERENCES,
        }
    )


def calculate(payload):
    dataset, baseline = resources()
    context = AnalysisContext(**payload["context"])
    if context.draws > 10000:
        raise ValueError("The web app supports up to 10,000 draws per analysis.")
    scenario = ScenarioConfig(**payload.get("scenario", {}))
    manual = payload.get("manual_probability")
    if manual is None and str(context.reference_date) != baseline.evaluation["reference_date"]:
        raise ValueError(
            "Use a manual baseline for a different cutoff date."
        )
    return analyze(
        dataset,
        context,
        scenario,
        baseline,
        manual,
        modified_at="User-applied web scenario",
        runtime_packages=PACKAGES,
    )


class handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type="application/json", filename=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(clean(body), ensure_ascii=False, allow_nan=False).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header(
            "Content-Type",
            content_type + ("; charset=utf-8" if content_type.startswith("text/") else ""),
        )
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            action = parse_qs(urlparse(self.path).query).get("action", ["metadata"])[0]
            if action == "health":
                return self.send(200, {"status": "ok", "version": "2.0.0"})
            if action != "metadata":
                return self.send(404, {"error": "Resource not found."})
            return self.send(200, metadata())
        except Exception:
            logging.exception("Web metadata unavailable")
            self.send(
                503,
                {"error": "Fighter records are unavailable. Try again."},
            )

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16000:
                return self.send(413, {"error": "The analysis request is too large."})
            payload = json.loads(self.rfile.read(length))
            action = parse_qs(urlparse(self.path).query).get("action", ["analyze"])[0]
            if action == "evidence":
                return self.send(200, evidence(payload))
            result = calculate(payload)
            if action == "analyze":
                return self.send(200, export_json(result), "application/json")
            exporters = {
                "html": (html_report, "text/html", "mma-report.html"),
                "json": (export_json, "application/json", "mma-analysis.json"),
                "zip": (export_bundle, "application/zip", "mma-analysis.zip"),
                "csv": (
                    lambda r: safe_csv(r["simulation"]["summary"]),
                    "text/csv",
                    "mma-results.csv",
                ),
            }
            if action not in exporters:
                return self.send(404, {"error": "Export format not found."})
            export, mime, filename = exporters[action]
            self.send(200, export(result), mime, filename)
        except (ValueError, KeyError, TypeError) as exc:
            logging.info("Invalid web scenario: %s", exc)
            self.send(
                422,
                {
                    "error": "Check the matchup and scenario. A historical baseline requires two prior bouts per fighter and a matching division. You can enter a manual baseline."
                },
            )
        except Exception:
            logging.exception("Web analysis failed")
            self.send(
                500,
                {
                    "error": "Analysis failed. Your inputs are still available; try again."
                },
            )
