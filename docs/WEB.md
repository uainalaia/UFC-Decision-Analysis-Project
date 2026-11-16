# Guided web edition

**[Open MMA Lab](https://mma-lab.vercel.app)** · [Repository home](../README.md)

The current web edition uses a Spanish five-step interface over the existing Python decision engine. Its burgundy identity, local IBM Plex fonts, contextual explanations and expandable details make the research easier to follow. These are actual application screenshots.

## Walkthrough

1. **Elige el combate - Choose the matchup.** Select the focal fighter, opponent, division and three/five-round format. Open the date/mode section when an explicitly assumed starting probability is needed.
2. **Revisa la evidencia - Review evidence.** Inspect retained earlier bouts and comparable striking/grappling rates. Missing observations are not invented as zeros; smoothed historical fractions are not forecasts of the next fight.
3. **Plantea tus supuestos - Declare assumptions.** Compare three fixed allocations. Start with neutral effects, then change coefficients deliberately. Effect and exposure-cost coefficients use log-odds; resistance is an assumed 0-1 index, not a measured defense percentage. Advanced controls expose uncertainty, draw count and seed.
4. **Compara estrategias - Compare strategies.** Run the scenario. Read the mean and central integration band, then expand regret, sensitivity, validation and the decision tree. A larger mean is distinct from a robust tactical preference.
5. **Guarda tu análisis - Save the record.** Export the last completed calculation. HTML supports offline reading with embedded fonts and SVG charts; CSV gives the summary table; JSON retains structured results; ZIP includes the report and reproducibility tables.

![Current web results and uncertainty](screenshots/web-results.png)

The default example is Khabib Nurmagomedov against Conor McGregor, before 2018-10-06. Neutral effects give three equal modeled utilities and no robust tactical preference. The baseline point forecast and simulated integrated mean are different summaries; a slight difference is expected.

## Edition boundaries

| Capability | Guided web | Local research edition |
|---|---|---|
| Interface | Five steps in Spanish | Eight detailed Streamlit views in English |
| Historical baseline | Prepared model with fixed 2018-10-06 cutoff | Prepared model or explicit training for a supported cutoff |
| Other dates | Scenario-only baseline assumed by the user | Scenario-only or explicitly prepared historical model |
| Simulation | 1,000 / 5,000 / 10,000 draws in the interface; API capped at 10,000 | Wider research controls within engine bounds |
| Sensitivity | Default diagnostics in results and JSON/ZIP | Additional editable ranges and grid exploration |
| Snapshot import and model training | Not exposed in the guided interface | Available explicitly |
| Exports | HTML, CSV, JSON and ZIP | HTML, CSV, JSON and ZIP with research plotting tools |

Static allocations, equations, neutral defaults and robustness thresholds are shared. Web inference does not refit the baseline. The Windows package wraps the local research interface; its existing installer is a separate release.

## Clean web setup

Use Git and Python 3.11+; Python 3.12 is recommended. From a fresh clone:

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe scripts/prepare_web.py
./.venv/Scripts/python.exe scripts/serve_web.py
```

Open `http://127.0.0.1:8510/`. Stop the server with Ctrl+C. On macOS/Linux, replace the executable path with `.venv/bin/python`.

Preparation copies public interface assets into `public/`. It obtains archive files from pinned upstream URLs, verifies each SHA-256 hash and writes the local snapshot under `web/research/data/`. The numeric model is tracked in `web/research/models/baseline.json`; no training command is needed for the default web example. Keep the source license and provenance with the archive.

## Vercel

The project is named **mma-lab**, with public domain **mma-lab.vercel.app**. Administration requires the owner's Vercel account. Share the public application link with readers rather than a deployment-specific URL.

The root `vercel.json` defines the Python function, the `/api/index` rewrite and the public build output. The build runs `python scripts/prepare_web.py`. `requirements.txt` lists inference dependencies; research extras add Streamlit, scikit-learn and Plotly for local work.

The frontend calls `api/index.py` for metadata, evidence, calculations and exports. `api/web_reports.py` produces the web's autonomous HTML and ZIP reports. These adapters call `src/mma_decision_lab/` rather than implementing another tactical model in JavaScript.

`.vercelignore` excludes local environments, build tools, private assistant state and unrelated generated outputs. Raw CSVs are excluded from Git; the build prepares them from recorded sources. Never commit `.env`, `.vercel`, private certificate keys or local logs.

## Startup and interpretation

Initial loading may be slow while the scientific runtime starts and the archive is checked. Caching applies within a running process; it does not guarantee a warm cloud instance for every visit. Faster startup is a proposed improvement, not a completed performance claim.

If loading fails, use the retry control and inspect local or Vercel application logs. For a rejected historical matchup, check that the fighters are distinct, both have two earlier retained bouts and their last divisions match the requested division. Otherwise select scenario-only mode and assume a starting probability between 1% and 99%.

The prepared forecast remains exploratory. Tactical effects, allocations and response weights are assumptions. Integration bands describe uncertainty supplied to this model, not causal confidence intervals or guaranteed real-world outcomes.
