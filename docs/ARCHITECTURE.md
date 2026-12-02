# Architecture

```mermaid
flowchart LR
  A[Published archive or authorized local CSVs] --> B[Validated canonical entities and rounds]
  B --> C[Strict earlier-date histories]
  C --> D[Chronological logistic forecasting]
  D --> E[Baseline and bootstrap parameters]
  F[Explicit tactical assumptions] --> G[Executable decision tree]
  E --> G
  G --> H[Shared-draw Monte Carlo]
  G --> I[One-way and two-way sensitivity]
  H --> J[Robustness and conditional explanation]
  I --> J
  J --> K[Guided web and autonomous exports]
  J --> L[Streamlit research interface and exports]
```

## Guided web

`web/index.html`, `web/app.css` and `web/app.js` implement the five-step English workflow. `web/components.js` contains shared presentation helpers and `web/analysis-view.js` renders the decision tree, simulation and sensitivity results. `api/index.py` handles metadata, evidence, calculations and downloads. It loads `web/research/models/baseline.json` and calls the same `analyze` service as the research interface.

`scripts/prepare_web.py` verifies the pinned archive and prepares public assets. `scripts/serve_web.py` serves equivalent routes locally at port 8510. Vercel uses `vercel.json` and the smaller dependency set in `requirements.txt`. The public domain is [mma-lab.vercel.app](https://mma-lab.vercel.app).

The frontend holds the context and completed result in browser memory; changing inputs invalidates the result. The API caches resources within a process, but cloud cold starts still apply. Calculation requests are capped at 10,000 draws. The prepared model has a fixed cutoff; alternate dates require an explicitly assumed baseline.

`api/web_reports.py` produces English offline HTML with embedded fonts and SVG charts, plus a ZIP containing the record and numerical tables. Research HTML continues to use Plotly. JSON and CSV serialization share the existing reporting helpers. See the [web guide](WEB.md) for edition boundaries.

## Shared analytical engine

`src/mma_decision_lab` is independent of Streamlit:

| Module | Responsibility |
|---|---|
| `schemas.py` | Immutable Pydantic entities, context, policy simplex and bounded scenario validation |
| `data.py` | Byte-only CSV ingestion, source identity mapping, round validation, exclusions, hashes and provenance |
| `features.py` | Long histories, strict-date profiles and vectorized fighter/date cumulative features |
| `forecasting.py` | Symmetric logistic pipeline, chronological development and testing, scoring, calibration, bootstrap |
| `persistence.py` | Numeric JSON model serialization with feature-order/dimension validation |
| `decision.py` | Preset policies, log-odds effects, terminal branches and expected utility |
| `simulation.py` | Shared parameter draws, integrated utilities, paired comparisons, regret and numerical convergence |
| `sensitivity.py` | Parameter bounds, deterministic grids, verified roots, tornado and robustness |
| `analysis.py` | Context validation and framework-independent orchestration |
| `charts.py` | Plotly presentation of already calculated results |
| `reporting.py` | Escaped standalone HTML, strict JSON, CSV formula protection and in-memory ZIP |
| `config.py` | Version, paths, seed, history rule, colors and references |

`app/main.py` installs the shell and native navigation; `app/screens/` contains the eight page entry points and `app/views.py` their focused views. `app/ui.py` supplies shared presentation, `app/state.py` owns atomic applied/draft/result state, `app/context.py` binds each rerun to the applied configuration, and `app/resources.py` loads immutable cached resources. `theme.py`, `app/styles.css` and `.streamlit/config.toml` share the presentation tokens and local fonts.

Data are cached by content-derived snapshot token; explicitly prepared chronological models are cached by snapshot/cutoff. The default persisted numeric baseline is loaded without fitting. A result identity includes the dataset, actual model identity, fighter order, reference date, division/rounds, relevant baseline input, scenario/uncertainty, seed and draw count. Changed inputs expose a previous record until Run analysis; an exact recent configuration can recover its existing result. Drafts remain independent of page widget cleanup. Uploads modify the in-memory session, never write a supplied path or deserialize executable objects; applying a new snapshot clears prior results, models and exports.

The baseline is intentionally not retrained on every slider interaction. Feature generation groups observations by fighter/date before shifting cumulative totals, so same-day observations cannot leak. Tactical simulation never accesses the target outcome.

The CLI, guided web and research UI call the same `analyze` service. Exports contain configuration, source hashes, implementation fingerprint, dependency versions and model evaluation. The web ships a prepared numeric model; the local research edition can prepare one explicitly. No live-data API or database server is required for local analysis. Public Vercel administration is separate from running the project locally.
