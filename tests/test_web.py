"""The web adapter must preserve the numerical engine and temporal boundary."""

import copy
import io
import json
import zipfile

import numpy as np
import pytest

from api.index import PACKAGES, calculate, metadata, resources
from api.web_reports import export_bundle, html_report
from mma_decision_lab.analysis import analyze
from mma_decision_lab.schemas import AnalysisContext, ScenarioConfig


@pytest.fixture(scope="module")
def payload():
    return {"context": metadata()["context"], "scenario": {}, "manual_probability": None}


def test_web_neutrality_and_reproducibility(payload):
    first = calculate(payload)
    second = calculate(payload)
    np.testing.assert_array_equal(
        first["simulation"]["utilities"], second["simulation"]["utilities"]
    )
    assert not first["recommendation"]["robust"]
    assert len(first["recommendation"]["mean_leaders"]) == 3


def test_web_matches_existing_engine_under_non_neutral_assumptions(payload):
    case = copy.deepcopy(payload)
    case["scenario"] = {
        "striking_effect": 0.6,
        "grappling_effect": 0.8,
        "resistance": 0.3,
        "effect_half_width": 0.1,
    }
    web = calculate(case)
    dataset, baseline = resources()
    direct = analyze(
        dataset,
        AnalysisContext(**case["context"]),
        ScenarioConfig(**case["scenario"]),
        baseline,
        runtime_packages=PACKAGES,
    )
    np.testing.assert_array_equal(web["simulation"]["utilities"], direct["simulation"]["utilities"])


def test_web_rejects_reusing_model_for_another_cutoff(payload):
    case = copy.deepcopy(payload)
    case["context"]["reference_date"] = "2015-01-01"
    with pytest.raises(ValueError, match="cutoff date"):
        calculate(case)


def test_web_limits_computation(payload):
    case = copy.deepcopy(payload)
    case["context"]["draws"] = 100000
    with pytest.raises(ValueError, match="10,000"):
        calculate(case)


def test_scenario_baseline_has_no_empirical_support(payload):
    case = copy.deepcopy(payload)
    case["manual_probability"] = 0.5
    result = calculate(case)
    assert result["baseline_probability"] == 0.5
    assert not result["baseline_evaluation"]["supported"]


def test_web_exports_are_offline_and_preserve_the_record(payload):
    result = calculate(payload)
    html = html_report(result)
    assert '<html lang="en">' in html
    assert "<svg " in html
    assert "data:font/woff2;base64," in html
    assert "<script src=" not in html
    with zipfile.ZipFile(io.BytesIO(export_bundle(result))) as archive:
        record = json.loads(archive.read("analysis.json"))
        assert record["context"] == result["context"]
        assert {"report.html", "tree.csv", "two_way.csv", "pairwise.csv"} <= set(
            archive.namelist()
        )
