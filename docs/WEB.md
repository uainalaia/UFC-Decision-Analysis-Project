# Guided web edition

**[Open MMA Lab](https://mma-lab.vercel.app)** · [Repository home](../README.md)

The English web edition runs a five-step interface over the Python decision engine. The Matchup screen shows credited fighter portraits. The Analysis screen exposes the weighted calculation for each decision-tree branch, an interactive sensitivity map and a Monte Carlo histogram.

## Walkthrough

1. **Matchup.** Select the focal fighter, opponent, division and scheduled rounds. Open **Data cutoff** to enter an explicitly assumed starting probability or use a different date.
2. **Evidence.** Inspect prior bouts, sample sizes, historical rates and the starting win probability.
3. **Scenario.** Compare the three opportunity allocations and set the assumed effects and resistance. Effects and exposure cost use log-odds. Resistance is a scenario index from 0 to 1. **Simulation settings** exposes cost, uncertainty, draw count and seed.
4. **Analysis.** Select a plan and an opponent response in **Decision tree** to inspect their weighted contribution. Compare the Monte Carlo distributions and paired differences. Click a **Sensitivity** cell to compare plans under that combination of assumptions, then review the robustness checks.
5. **Export.** Download the last completed calculation. HTML embeds fonts and charts for offline reading. CSV contains the strategy summary. JSON includes inputs, tree and sensitivity. ZIP bundles the report and reproducibility tables.

![Current web results and uncertainty](screenshots/web-results.png)

The default example is Khabib Nurmagomedov against Conor McGregor, before 2018-10-06. Neutral effects give three equal modeled utilities and no robust tactical preference. The baseline point forecast and simulated integrated mean are different summaries; a slight difference is expected.

## Edition boundaries

| Capability | Guided web | Local research edition |
|---|---|---|
| Interface | Five guided steps in English | Eight detailed Streamlit views in English |
| Historical baseline | Prepared model with fixed 2018-10-06 cutoff | Prepared model or explicit training for a supported cutoff |
| Other dates | Scenario-only baseline assumed by the user | Scenario-only or explicitly prepared historical model |
| Simulation | 1,000 / 5,000 / 10,000 draws in the interface; API capped at 10,000 | Wider research controls within engine bounds |
| Sensitivity | Interactive default two-variable grid, one-variable results and JSON/ZIP export | Additional editable axes and ranges |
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

Open `http://127.0.0.1:8510/`. Stop the server with Ctrl+C. Use `--port 0 --open` to open the app on an available port. On macOS/Linux, replace the executable path with `.venv/bin/python`.

Preparation copies public interface assets into `public/`. It obtains archive files from pinned upstream URLs, verifies each SHA-256 hash and writes the local snapshot under `web/research/data/`. The numeric model is tracked in `web/research/models/baseline.json`; no training command is needed for the default web example. Keep the source license and provenance with the archive.

## Vercel

The project is named **mma-lab**, with public domain **mma-lab.vercel.app**. Administration requires the owner's Vercel account. Share the public application link with readers rather than a deployment-specific URL.

The root `vercel.json` defines the Python function, the `/api/index` rewrite and the public build output. For a CLI release, run `python scripts/prepare_web.py` in the deployment directory before upload so that Vercel discovers the generated `public/` directory. Confirm the upload includes the English static assets and the Python API. The Vercel build checks the pinned archive and regenerates the assets. `requirements.txt` lists inference dependencies; research extras add Streamlit, scikit-learn and Plotly for local work.

A release check should load the production homepage, run the neutral and alternative scenarios, and download the HTML report. For the expected results, see [the example in the README](../README.md#the-five-step-workflow).

The frontend calls `api/index.py` for metadata, evidence, calculations and exports. `api/web_reports.py` produces the web's autonomous HTML and ZIP reports. These adapters call `src/mma_decision_lab/` rather than implementing another tactical model in JavaScript.

`.vercelignore` excludes local environments, build tools, private assistant state and unrelated generated outputs. Raw CSVs are excluded from Git; the build prepares them from recorded sources. Never commit `.env`, `.vercel`, private certificate keys or local logs.

## Startup and interpretation

Initial loading may be slow while the scientific runtime starts and the archive is checked. Caching applies within a running process; it does not guarantee a warm cloud instance for every visit. Faster startup is a proposed improvement, not a completed performance claim.

If loading fails, use the retry control and inspect local or Vercel application logs. For a rejected historical matchup, check that the fighters are distinct, both have two earlier retained bouts and their last divisions match the requested division. Otherwise select scenario-only mode and assume a starting probability between 1% and 99%.

The prepared forecast remains exploratory. Tactical effects, allocations and response weights are assumptions. Integration bands describe uncertainty supplied to this model, not causal confidence intervals or guaranteed real-world outcomes.
