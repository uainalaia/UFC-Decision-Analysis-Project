"""Small, self-contained English exports for the serverless web edition."""

import io
import json
import zipfile
from html import escape

import pandas as pd

from mma_decision_lab.reporting import clean, export_json, safe_csv
from mma_decision_lab.theme import font_css


def html_report(result):
    names = " vs. ".join(escape(n) for n in result["names"])
    tables = []
    frames = {
        "Strategy comparison": result["simulation"]["summary"],
        "Paired differences": result["simulation"]["pairwise"],
        "Convergence": result["simulation"]["convergence"],
        "First Monte Carlo draws": result["simulation"]["sample_draws"],
        "Decision tree": result["tree"],
        "Branch adjustments": result["tree_trace"],
        "One-way sensitivity": result["one_way"],
        "Decision regions": result["two_way"],
        "Margin sensitivity": result["tornado"],
    }
    if trace := result["baseline_trace"]:
        frames = {
            "Baseline contributions": pd.DataFrame(trace["features"]),
            **frames,
        }
    for label, frame in frames.items():
        tables.append(
            f'<details><summary>{label}</summary><div class="scroll">{frame.to_html(index=False, escape=True, border=0)}</div></details>'
        )
    bars = []
    for row in result["simulation"]["summary"].to_dict("records"):
        bars.append(
            f'<p>{escape(row["policy"])} · {row["expected_utility"]:.1%} · central 95%: {row["lower_95"]:.1%}–{row["upper_95"]:.1%}</p><svg role="img" aria-label="Probability interval" viewBox="0 0 500 24"><rect x="0" y="8" width="500" height="8" fill="#eee"/><rect x="{500 * row["lower_95"]}" y="8" width="{500 * (row["upper_95"] - row["lower_95"])}" height="8" fill="#c7919f"/><rect x="{500 * row["expected_utility"]}" y="3" width="3" height="18" fill="#882a3a"/></svg>'
        )
    record = escape(
        json.dumps(clean(json.loads(export_json(result))), ensure_ascii=False, indent=2)
    )
    conclusion = (
        "Conditional preference within the tested range."
        if result["recommendation"]["robust"]
        else "No robust preference under these assumptions."
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MMA Decision Lab · {names}</title><style>{font_css(embed=True)}body{{font:15px/1.65 'IBM Plex Sans',sans-serif;color:#25262a;max-width:1000px;padding:32px;margin:auto}}h1{{font-size:32px}}svg{{max-width:650px;width:100%;height:28px}}table{{border-collapse:collapse;font-size:12px;width:100%}}td,th{{padding:8px;text-align:right;border-bottom:1px solid #ddd;white-space:nowrap}}td:first-child,th:first-child{{text-align:left}}details{{margin:24px 0}}summary{{cursor:pointer;font-weight:600}}.scroll{{overflow:auto}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px}}@media print{{details{{display:block}}summary{{font-weight:bold}}body{{padding:0}}}}</style><h1>MMA Decision Lab</h1><p>Built by Omar</p><h2>{names}</h2><p>Bouts before {result["context"]["reference_date"]} · {result["context"]["draws"]} draws · seed {result["context"]["seed"]}</p><h2>{conclusion}</h2><p>Expected utility is modeled win probability weighted across opponent responses. Bands reflect uncertainty in the supplied parameters. Tactical effects are scenario assumptions.</p>{"".join(bars)}<p>All charts use a 0% to 100% scale. Each plan uses a fixed allocation of standing, clinch and ground opportunities.</p>{"".join(tables)}<details><summary>Full record</summary><pre>{record}</pre></details><footer>Independent of the UFC.</footer></html>"""


def export_bundle(result):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("report.html", html_report(result))
        archive.writestr("analysis.json", export_json(result))
        for name, frame in {
            "results": result["simulation"]["summary"],
            "pairwise": result["simulation"]["pairwise"],
            "convergence": result["simulation"]["convergence"],
            "sample_draws": result["simulation"]["sample_draws"],
            "tree": result["tree"],
            "tree_trace": result["tree_trace"],
            "one_way": result["one_way"],
            "two_way": result["two_way"],
            "tornado": result["tornado"],
        }.items():
            archive.writestr(name + ".csv", safe_csv(frame))
    return stream.getvalue()
