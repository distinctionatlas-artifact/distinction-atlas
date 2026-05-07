# Reviewer quickstart

This file is intended for a reviewer who wants to check whether the artifact runs and whether the main claim is visible without reading all code.

## Fast path

```bash
pip install -r requirements.txt
python -u scripts/run_smoke_test.py
```

Expected terminal payload includes `mode: smoke` and `n_rows: 96`.

Open:

```text
outputs/smoke/fig_readability_phase.png
```

The expected qualitative pattern is:

- manifest split is readable for manifest and audit observers;
- hidden split is low-readability for manifest observers and high-readability for audit/full observers;
- null stationary can be falsely split by the intentionally brittle low manifest observer;
- compression trap is rescued by audit access and collapses under inadequate manifest-only access.

## Blind protocol

```bash
python -u scripts/run_blind_protocol.py
```

The script writes a public observed challenge table and a private label table. The observer sees only the observed feature streams; private labels are used only after recognition to compute metrics.

Primary files:

```text
outputs/blind_protocol/challenge_table_observed.csv
outputs/blind_protocol/challenge_labels_private_for_scoring.csv
outputs/blind_protocol/blind_results.csv
outputs/blind_protocol/blind_summary.csv
outputs/blind_protocol/blind_protocol_report.json
```

The v0.3 expected aggregate pattern is that `audit_high` and `full_ecology` reach near-perfect blind readability, while manifest-only observers either collapse hidden regimes or hallucinate splits in the null control.
