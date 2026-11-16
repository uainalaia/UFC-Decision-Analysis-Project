# Reproducibility

## Guided web

Open [MMA Lab](https://mma-lab.vercel.app), or follow the [clean web setup](WEB.md#clean-web-setup). The current web interface has five steps in Spanish. It uses the tracked numeric model at `web/research/models/baseline.json` with fixed historical cutoff 2018-10-06; it does not require training for the default example.

`scripts/prepare_web.py` verifies the pinned snapshot and prepares the local archive plus static assets. The web dependency ranges are in `requirements.txt`; the larger research environment is recorded in `requirements.lock`. Record the actual package versions from each exported analysis before comparing runs. The web records only the inference packages it uses; training libraries are not needed to apply the numeric model.

For a web record, retain the matchup, date, division, rounds, baseline mode, effect coefficients, uncertainty settings, response weights, seed and draw count. Download JSON or ZIP from **Guarda tu análisis**. The ZIP contains the report, configuration, summary, paired differences, convergence, tree, one-way/two-way sensitivity and tornado tables. Reusing a seed is meaningful only with the same inputs, numeric model, algorithms and compatible dependency versions.

Web HTML is a Spanish autonomous document with embedded fonts and SVG charts. Local research HTML uses Plotly. Formatting and byte identity across these reports are not expected; compare the recorded numerical quantities.

## Frozen inputs

The tracked `data/manifests/snapshot.json` identifies commit `5e38ebeb9bb854c9ab4359f8f6f5b444328c555c` and SHA-256 hashes for the published source CSVs, README and upstream license. The fetch command honors this commit by default. Raw and processed data are intentionally excluded from Git. Existing authorized local copies must match the recorded hashes; uploads become a separately labeled in-memory snapshot.

`requirements.lock` pins dependencies with hashes. The validated environment uses Python 3.12.14 on Windows. `uv pip sync requirements.lock` and `uv pip install --no-deps -e .` reconstruct the application environment. Analysis JSON records Python/package versions and the SHA-256 fingerprint of analytical source files.

## Historical example

```powershell
.venv/Scripts/python.exe scripts/run_example_analysis.py
```

This selects Khabib Nurmagomedov (source ID `032cc3922d871c7f`) against Conor McGregor (`f4c49976c75c5ab2`), before 2018-10-06, Lightweight, five scheduled rounds, seed 422, 5,000 draws, neutral effects. Both profiles have ten retained earlier bouts. All target-date information is excluded from feature generation/training.

For an explicitly hypothetical nonneutral example:

```powershell
.venv/Scripts/python.exe scripts/run_example_analysis.py --illustrative
```

This uses the documented illustrative tactical assumptions, **not** estimated intervention effects. Outputs go to `reports/generated/`: offline report, JSON record, result CSV, reproducibility ZIP, calibration, partitions and benchmark. Numeric model parameters are saved to `models/baseline.json`.

Reproduce an exported record:

```powershell
.venv/Scripts/python.exe scripts/run_example_analysis.py --config reports/generated/analysis.json --output reports/generated/reproduced
```

The CLI refuses a snapshot-version mismatch. Same versions, inputs, context, assumptions and seed reproduce analytical numeric outputs within 1e-12 in the tested environment. Created timestamps and Plotly HTML element IDs may differ; HTML byte identity is not promised. The command does not deserialize the exported JSON as Python code or model objects.

## Classroom path: current guided web (3-5 minutes)

1. In **Elige el combate**, keep the default Khabib/McGregor example and identify the earlier-date cutoff.
2. In **Revisa la evidencia**, compare rates and the ten earlier retained bouts per fighter.
3. In **Plantea tus supuestos**, retain neutral effects for the first calculation. Compare the three static allocations.
4. Click **Calcular y comparar**. All three utilities tie and no robust tactical preference is established.
5. Expand regret, sensitivity, validation and the decision tree in **Compara estrategias**. Explain why the exploratory baseline does not support a robust recommendation.
6. Optionally return to assumptions and deliberately change one effect. Identify it as hypothetical, calculate again and compare the result.
7. In **Guarda tu análisis**, download JSON/ZIP and distinguish observations, estimates, assumptions and calculated outputs.

The deployed web calls its Python API; it does not request a live sports feed. The local research workflow can run without Internet after dependencies and source data are prepared. The worked notebook verifies utility arithmetic with explicitly mathematical fixtures; it contains no fictitious UFC observations.
