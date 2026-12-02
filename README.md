# MMA Decision Lab

MMA Decision Lab compares pre-fight tactical priorities under explicit assumptions. The English web app shows how historical evidence, the decision tree, simulation, and sensitivity lead to a conditional result.

**[Open MMA Lab](https://mma-lab.vercel.app)** · **[One-page project update (English PDF)](output/pdf/MMA_Lab_Project_Progress_Brief.pdf)** · **[Web guide and setup](docs/WEB.md)**

![Current guided web: choose a matchup](docs/screenshots/web-matchup.png)

## What the system does

The lab combines strictly earlier-date fighter evidence, a logistic baseline forecast and user-declared tactical effects to compare three static plans: **striking priority, grappling priority and balanced priority**. It calculates expected utility, shared-draw Monte Carlo uncertainty, regret and sensitivity, then preserves the research record in HTML, CSV, JSON or ZIP.

Tactical effects are assumptions, not identified causal effects. A higher average does not automatically justify a recommendation. If the evidence and robustness criteria are not met, the system reports **no robust tactical preference**.

## The five-step workflow

| Step | What you do | Decision-analysis concept |
|---|---|---|
| 1. Matchup | Select the focal fighter, opponent, division and scheduled rounds. | Decision context and evidence cutoff |
| 2. Evidence | Review earlier records and the starting win probability. | Observations and estimates |
| 3. Scenario | Compare three allocations and set tactical effects and uncertainty. | Alternatives, assumptions and chance branches |
| 4. Analysis | Inspect the weighted decision tree, Monte Carlo histogram, sensitivity map and robustness checks. | Expected utility and robustness |
| 5. Export | Download the result with its assumptions, seed and provenance. | Reproducibility |

<details>
<summary>See the strategy comparison</summary>

![Neutral scenario: equal utilities and no robust preference](docs/screenshots/web-results.png)

</details>

The default example is **Khabib Nurmagomedov vs. Conor McGregor, before 6 October 2018**, Lightweight, five rounds. Both profiles contain ten retained earlier bouts; the entire target calendar date is excluded. The web's prepared historical model has this fixed cutoff. Other dates use an explicitly assumed baseline in scenario-only mode. Historical prediction requires two earlier retained bouts for each fighter and a matching last recorded division.

To reproduce the presentation example, run the default neutral scenario with 5,000 draws and seed 422. All three plans average 68.79%. Then set **Grappling effect** to **1.00** and **Opponent resistance** to **0.20**. The means become 72.31% for Grappling, 69.40% for Balanced and 65.62% for Striking. The conclusion still reports no robust preference under the tested assumptions.

## Run the guided web locally

Prerequisites: Git, Python 3.11 or newer (3.12 recommended), and Internet for the initial dependency and archive downloads. The web loads its prepared numeric model without retraining.

```powershell
git clone https://github.com/uainalaia/UFC-Decision-Analysis-Project.git
cd UFC-Decision-Analysis-Project
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe scripts/prepare_web.py
./.venv/Scripts/python.exe scripts/serve_web.py
```

Open **http://127.0.0.1:8510/**. On Windows, after installing the dependencies, `Abrir MMA Lab.cmd` prepares the assets and opens the app on an available port. On macOS/Linux, replace the executable path with `.venv/bin/python`.

Preparation builds `public/`, downloads the archive pinned by the snapshot manifest and checks its SHA-256 hashes. Raw CSVs, generated assets, environments, credentials and signing material are excluded from Git. The prepared web baseline is tracked as numeric JSON in `web/research/models/baseline.json`.

For deployment, exports, startup behavior and edition boundaries, see **[the web guide](docs/WEB.md)**.

## Research and Windows editions

The local **Streamlit research edition** retains eight detailed views, explicit model training, custom sensitivity ranges and compatible CSV snapshot import. Its interface is in English. It shares the numerical engine with the guided web.

For the complete research environment, start from a virtual environment and run:

```powershell
./.venv/Scripts/python.exe -m pip install -r requirements.lock
./.venv/Scripts/python.exe -m pip install --no-deps -e .
./.venv/Scripts/python.exe scripts/fetch_snapshot.py
./.venv/Scripts/python.exe scripts/train_baseline.py --as-of 2018-10-06
./.venv/Scripts/python.exe -m streamlit run app/main.py
```

`requirements.lock` records the existing research environment; `requirements.txt` declares the smaller web dependency set. Alternatively, `pip install -e ".[local]"` installs research extras using their declared version ranges. See [reproducibility](docs/REPRODUCIBILITY.md) before comparing runs across environments.

The **Windows desktop package** is documented in [DESKTOP.md](docs/DESKTOP.md). Installers are built locally and are not committed to Git. The [20-page visual guide](output/pdf/MMA_Decision_Lab_Guia_Visual_de_Uso.pdf) describes the earlier research interface, not the current five-step web layout.

## Research status and limits

The frozen archive contains **8,962 input rows and 8,420 retained bouts**. The default forecast was evaluated on **527 chronologically held-out bouts**. Its Brier score is about **0.2425**, versus **0.2500** for a fixed 50/50 forecast, but the 95% resampling interval for the difference includes zero. The baseline remains **exploratory**; this does not establish tactical causality or a validated coaching prescription.

The archive is not a live feed. Public records may contain retrospective corrections; full independent primary-source reconciliation and original-source reuse rights remain unresolved. Initial cloud loading can be slow while the scientific runtime and archive initialize. More simulation draws reduce numerical error, not missing evidence or startup time. See the [model card](docs/MODEL_CARD.md), [methodology](docs/METHODOLOGY.md) and [limitations](docs/LIMITATIONS.md).

## Checks and documentation

```powershell
./.venv/Scripts/python.exe -m pip install -e ".[dev]"
./.venv/Scripts/python.exe scripts/prepare_web.py
./.venv/Scripts/python.exe -m pytest -q
./.venv/Scripts/python.exe -m ruff check src app api scripts tests desktop
```

Tests cover temporal exclusion, numeric model persistence, utilities, reproducibility, paired comparisons, sensitivity, exports and application workflows. Focused web checks compare the adapter with the same numerical engine. Historical test counts are dated records, not live CI results.

- [Web walkthrough, setup and deployment](docs/WEB.md)
- [Architecture and edition boundaries](docs/ARCHITECTURE.md)
- [Reproducing an analysis](docs/REPRODUCIBILITY.md)
- [Mathematical methodology](docs/METHODOLOGY.md) and [data dictionary](docs/DATA_DICTIONARY.md)
- [Web design and fighter photo credits](docs/WEB_DESIGN_BRIEF.md)
- [Model card](docs/MODEL_CARD.md) and [validation records](docs/VALIDATION.md)
- [Development log](docs/DEVELOPMENT_LOG.md)
- [Earlier Streamlit redesign and visual review](docs/REDESIGN_V2_VALIDATION.md)

Independent academic project. Not affiliated with or endorsed by UFC. No wagering functionality.
