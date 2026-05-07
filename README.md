# DistinctionAtlas

**A generative benchmark for interface-dependent regime readability.**

DistinctionAtlas operationalizes the question *when do differences become stable, recoverable regimes?* It treats regime readability as an interface-dependent property: the same generated distinction can be same-regime, surface-only, latent/hidden, manifest-readable, or phantom depending on support, observer interface, query coverage, compression budget, and scoring protocol.

The project is packaged as a reviewer-facing evaluation artifact: deterministic generators, closure-readout phase diagnostics, readout configurations, blind challenge construction, smoke tests, Docker execution, synthetic snapshot metadata, and paper-ready figures.

## Current status

This is **v0.4.4**. Compared with v0.4.3, it adds a Related Work-supported paper framing, conventional baselines, generator-family holdout, audit-channel negative controls, a supplementary hybrid noisy-background demo, and a faster CPU-only recognition path. The new code computes:

- interface-visible readout difference `D_obs(t)`;
- closure separation `K_gap(t)`;
- persistent readout evidence `P_D(t)`;
- crossing times `t_D`, `t_K`, and `t_M`;
- phase labels: same-regime, surface-only, latent-split, manifest-split, manifest+;
- interface-space manifest probability and boundary uncertainty;
- blind-protocol outcomes re-expressed as phase labels.

The original observer-atlas benchmark, blind protocol, smoke test, Docker path, synthetic snapshot, Croissant/RAI metadata, and reproducibility checks remain included.

## NeurIPS E&D posture

DistinctionAtlas is framed as an **executable evaluation artifact**: benchmark suite, data generator, readout protocol, phase diagnostic, and reproducibility package. The bundled CSV snapshot is supporting material. If the snapshot is treated as a dataset contribution, replace placeholder URLs in the Croissant file and validate the final metadata/dataset pair.

## Core claim

Visible difference, generator-supported closure, and interface readability are non-equivalent. A distinction can be:

- **same-regime**: no supported split and no readout;
- **surface-only / phantom**: readout without support;
- **latent / hidden**: support without sufficient persistent readout;
- **manifest-readable**: support and persistent recoverable readout coincide;
- **manifest-complement**: a stronger stress-test case with large closure and readout.

In the paper text, **regime readability** remains a conceptual bridge, but the artifact presents the measurable object as **regime readability**.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -u scripts/run_smoke_test.py
```

Expected outputs:

```text
outputs/smoke/results.csv
outputs/smoke/summary.csv
outputs/smoke/summary.json
outputs/smoke/fig_readability_phase.png
```

## Run the v0.4.4 phase grammar

```bash
python -u scripts/run_phase_grammar.py
```

Expected outputs:

```text
outputs/phase_grammar/phase_regime_table.csv
outputs/phase_grammar/interface_sweep.csv
outputs/phase_grammar/observer_phase_outcome_summary.csv
outputs/phase_grammar/phase_grammar_report.json
outputs/phase_grammar/fig_1_archetypal_split_grammar.png
outputs/phase_grammar/fig_2_interface_phase_map.png
outputs/phase_grammar/fig_3_regime_overview.png
outputs/phase_grammar/fig_4_observer_phase_outcomes.png
outputs/phase_grammar/fig_appendix_latent_split_diagnostic.png
```

## Run the blind protocol

```bash
python -u scripts/run_blind_protocol.py
```

Expected outputs:

```text
outputs/blind_protocol/challenge_table_observed.csv
outputs/blind_protocol/challenge_labels_private_for_scoring.csv
outputs/blind_protocol/blind_results.csv
outputs/blind_protocol/blind_summary.csv
outputs/blind_protocol/blind_protocol_report.json
outputs/blind_protocol/fig_3_blind_protocol_summary.png
outputs/blind_protocol/fig_4_blind_readability_phase.png
```

The observed challenge table intentionally excludes mechanism names and latent regime labels. The private label table is used only for scoring and reproducibility audits.

## Run stress checks

```bash
python -u scripts/run_stress_tests.py
```

Expected outputs:

```text
outputs/stress_tests/threshold_sweep_results.csv
outputs/stress_tests/threshold_sweep_summary.csv
outputs/stress_tests/audit_noise_results.csv
outputs/stress_tests/audit_noise_summary.csv
outputs/stress_tests/audit_control_summary.csv
outputs/stress_tests/paper_stress_table.csv
outputs/stress_tests/paper_audit_control_table.csv
outputs/stress_tests/stress_report.json
```

These checks perturb detection thresholds and degrade the audit channel to verify that audit/full-interface performance is not treated as direct latent-label access.


## Run conventional baselines and holdout checks

```bash
python -u scripts/run_baselines.py
python -u scripts/run_holdout.py
python -u scripts/run_hybrid_demo.py
```

Expected outputs include:

```text
outputs/baselines/paper_baseline_table.csv
outputs/holdout/paper_holdout_table.csv
outputs/hybrid_demo/hybrid_summary.csv
outputs/hybrid_demo/fig_hybrid_demo.png
```

These scripts are intended to address reviewer concerns that the artifact is only a hand-designed toy: conventional observed-trajectory baselines are scored under the same grammar, held-out generator families are evaluated after interface defaults are fixed, and the hybrid demo embeds the split in a noisy AR-style background.

## Reproduce paper-supporting figures

```bash
python -u scripts/reproduce_paper_figures.py
```

Expected outputs:

```text
outputs/full/results.csv
outputs/full/summary.csv
outputs/full/run_report.json
outputs/full/fig_1_readability_phase.png
outputs/full/fig_2_error_modes.png
```

## Validate artifact

```bash
python -u scripts/validate_artifact.py
```

Expected outputs:

```text
outputs/validation/validation_report.json
outputs/validation/qualitative_checks.csv
outputs/validation/validation_readability_phase.png
outputs/validation/validation_error_modes.png
```

Run the v0.4.4 reviewer-facing command sequence:

```bash
python -u scripts/run_all.py
```

`run_all.py` runs the v0.4.4 phase grammar, smoke test, full grid figures, blind protocol, conventional baselines, stress checks, holdout, hybrid demo, synthetic snapshot generation, and validation. On the packaged CPU test run it completed in about 29 seconds. The legacy resource-query sweep remains available separately:

```bash
python -u scripts/run_phase_sweep.py
```


## Final submission helpers

After creating an anonymous review repository, update Croissant URLs and run the local readiness checker:

```bash
python scripts/set_review_urls.py --repo-url <ANONYMOUS_REPO_URL>
python scripts/check_submission_ready.py
```

Copy-paste OpenReview fields are in `paper/openreview_fields_v0_4_4.md`; the final submission runbook is in `docs/SUBMISSION_FINAL_STEPS.md`.

## Docker

```bash
docker build -t distinction-atlas .
docker run --rm -v "$PWD/outputs:/app/outputs" distinction-atlas
```

The default Docker command runs the smoke test. For phase grammar reproduction, run:

```bash
docker run --rm -v "$PWD/outputs:/app/outputs" distinction-atlas python -u scripts/run_phase_grammar.py
```

## Generate dataset snapshot

```bash
python -u scripts/generate_dataset_snapshot.py
```

This writes:

```text
data/generated/distinction_atlas_synthetic_v0_3.csv
```

The accompanying starter Croissant metadata is in:

```text
data/metadata/croissant.json
```

If the static snapshot is submitted as a dataset contribution, validate the Croissant file with the official validator and replace placeholder URLs with the final anonymous hosted dataset page. If the submission is framed as an executable codebase, the snapshot remains supporting material.

## Repository layout

```text
configs/                  Human-readable benchmark configs
docs/                     Artifact, reproducibility, and reviewer documentation
src/distinction_atlas/    Generators, observers, metrics, protocols, phase grammar
scripts/                  Reviewer-facing run commands
data/                     Synthetic snapshot and metadata
paper/                    OpenReview abstract, LaTeX paper, checklist, compiled PDF
outputs/                  Generated reports and figures
```

## Minimal paper positioning

**Title:** DistinctionAtlas: A Generative Benchmark for Interface-Dependent Regime Readability

**One-line contribution:** DistinctionAtlas provides executable tests showing that visible difference, generator support, and interface readability are non-equivalent evaluation outcomes rather than one trajectory-level accuracy score.
