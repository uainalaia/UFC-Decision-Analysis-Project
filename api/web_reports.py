"""Small, self-contained Spanish exports for the serverless web edition."""

import io
import json
import zipfile
from html import escape

from mma_decision_lab.reporting import clean, export_json, safe_csv
from mma_decision_lab.theme import font_css


def html_report(result):
    names = " frente a ".join(escape(n) for n in result["names"])
    tables = []
    frames = {
        "Comparación de estrategias": result["simulation"]["summary"],
        "Diferencias pareadas": result["simulation"]["pairwise"],
        "Convergencia": result["simulation"]["convergence"],
        "Árbol de decisión": result["tree"],
        "Sensibilidad a un supuesto": result["one_way"],
        "Regiones de decisión": result["two_way"],
        "Sensibilidad del margen": result["tornado"],
    }
    for label, frame in frames.items():
        tables.append(
            f'<details><summary>{label}</summary><div class="scroll">{frame.to_html(index=False, escape=True, border=0)}</div></details>'
        )
    bars = []
    for row in result["simulation"]["summary"].to_dict("records"):
        bars.append(
            f'<p>{escape(row["policy"])} · {row["expected_utility"]:.1%} · rango central 95%: {row["lower_95"]:.1%}–{row["upper_95"]:.1%}</p><svg role="img" aria-label="Intervalo de probabilidad" viewBox="0 0 500 24"><rect x="0" y="8" width="500" height="8" fill="#eee"/><rect x="{500 * row["lower_95"]}" y="8" width="{500 * (row["upper_95"] - row["lower_95"])}" height="8" fill="#c7919f"/><rect x="{500 * row["expected_utility"]}" y="3" width="3" height="18" fill="#882a3a"/></svg>'
        )
    record = escape(
        json.dumps(clean(json.loads(export_json(result))), ensure_ascii=False, indent=2)
    )
    conclusion = (
        "Existe una preferencia condicional."
        if result["recommendation"]["robust"]
        else "No hay una preferencia táctica robusta bajo estos supuestos."
    )
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MMA Decision Lab · {names}</title><style>{font_css(embed=True)}body{{font:15px/1.65 'IBM Plex Sans',sans-serif;color:#25262a;max-width:1000px;padding:32px;margin:auto}}h1{{font-size:32px}}svg{{max-width:650px;width:100%;height:28px}}table{{border-collapse:collapse;font-size:12px;width:100%}}td,th{{padding:8px;text-align:right;border-bottom:1px solid #ddd;white-space:nowrap}}td:first-child,th:first-child{{text-align:left}}details{{margin:24px 0}}summary{{cursor:pointer;font-weight:600}}.scroll{{overflow:auto}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px}}@media print{{details{{display:block}}summary{{font-weight:bold}}body{{padding:0}}}}</style><h1>MMA Decision Lab</h1><p>Creado por Omar · Registro de la edición web</p><h2>{names}</h2><p>Evidencia anterior al {result["context"]["reference_date"]} · {result["context"]["draws"]} simulaciones · semilla {result["context"]["seed"]}</p><h2>{conclusion}</h2><p>La utilidad esperada es la probabilidad modelada de victoria al ponderar posibles respuestas del rival. Las bandas integran parámetros y supuestos, no garantizan un desenlace. Los efectos tácticos son hipótesis, no efectos causales estimados. Mayor promedio no significa una recomendación robusta.</p>{"".join(bars)}<p>Escala común de 0 a 100%. Las alternativas son asignaciones fijas de oportunidades de pie, clinch y suelo.</p>{"".join(tables)}<details><summary>Registro completo: supuestos, evidencia, validación, límites y fuentes</summary><pre>{record}</pre></details><footer>Prototipo académico independiente, no afiliado a UFC. Documento autónomo: incluye fuentes y gráficos sin depender de Internet.</footer></html>"""


def export_bundle(result):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("informe.html", html_report(result))
        archive.writestr("analysis.json", export_json(result))
        for name, frame in {
            "results": result["simulation"]["summary"],
            "pairwise": result["simulation"]["pairwise"],
            "convergence": result["simulation"]["convergence"],
            "tree": result["tree"],
            "one_way": result["one_way"],
            "two_way": result["two_way"],
            "tornado": result["tornado"],
        }.items():
            archive.writestr(name + ".csv", safe_csv(frame))
    return stream.getvalue()
