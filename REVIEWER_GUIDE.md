# Reviewer Guide

This artifact is designed to be checked in three increasingly expensive passes.

## 1. Smoke test

```bash
python -u scripts/run_smoke_test.py
```

Expected outputs:

```text
outputs/smoke/results.csv
outputs/smoke/summary.csv
outputs/smoke/summary.json
outputs/smoke/fig_readability_phase.png
```

The smoke test should show the central observer-atlas pattern: visible splits are readable by manifest observers, hidden splits collapse under manifest-only access, audit observers rescue hidden splits, and a brittle low-resource observer can hallucinate false regime readout on a null trajectory.

## 2. v0.4.4 phase grammar

```bash
python -u scripts/run_phase_grammar.py
```

Expected outputs:

```text
outputs/phase_grammar/phase_regime_table.csv
outputs/phase_grammar/interface_sweep.csv
outputs/phase_grammar/observer_phase_outcome_summary.csv
outputs/phase_grammar/fig_1_archetypal_split_grammar.png
outputs/phase_grammar/fig_2_interface_phase_map.png
outputs/phase_grammar/fig_3_regime_overview.png
outputs/phase_grammar/fig_4_observer_phase_outcomes.png
```

The phase grammar checks whether visible readout, closure support, and persistent manifestation separate cleanly. Reviewers should see surface-only, latent, and manifest cases as distinct timed grammars rather than as thresholds of one scalar score.


## 3. Stress checks

```bash
python -u scripts/run_stress_tests.py
```

This runs threshold perturbations and audit-channel degradation checks. Reviewers should see the split-call tradeoff move with the threshold and audit/full-interface rescue degrade when the audit stream is noised, which guards against interpreting audit access as direct latent-label access. Outputs are written to `outputs/stress_tests/`.


## 4. Baselines, holdout, and audit negative controls

```bash
python -u scripts/run_baselines.py
python -u scripts/run_holdout.py
python -u scripts/run_hybrid_demo.py
```

Reviewers should see that observed-only baselines recover visible splits but collapse hidden supported regimes, while full-feature access succeeds only when audit/tension streams are part of the interface. The holdout check evaluates `compression_trap` and `feedback_closure` after default interfaces are fixed; the hybrid demo is a noisy-background sanity check, not a real external-domain validation.

## 5. End-to-end validation

```bash
python -u scripts/validate_artifact.py
```

This validates JSON configs, Croissant/RAI starter fields, required result columns, score ranges, observer-atlas qualitative invariants, and phase-grammar invariants. It writes:

```text
outputs/validation/validation_report.json
outputs/validation/qualitative_checks.csv
```

A complete local run is available via:

```bash
python -u scripts/run_all.py
```

`run_all.py` runs the v0.4.4 phase grammar, smoke test, full grid figures, blind protocol, conventional baselines, stress checks, holdout, hybrid demo, synthetic snapshot generation, and validation. The packaged CPU run reports status=passed in `outputs/run_all_report.json`. The legacy resource-query sweep remains available separately via `python -u scripts/run_phase_sweep.py`.

## What reviewers should look for

The benchmark contribution is not that a particular detector is best. The contribution is the evaluation protocol: a controlled generator suite where the same supported distinction can be readable, hidden, falsely inferred, collapsed, or misread depending on the observer interface.

The main phase outcomes are:

- `same-regime`: no support and no readout.
- `surface-only`: readout without closure support in the closure-readout module.
- `phantom`: readout under a no-split generator in the observer-atlas module.
- `latent-hidden`: supported split without sufficient observer readout.
- `manifest-readable`: support and persistent recoverable readout coincide.
- `misread-partial`: a split is detected but the recovered distinction is poorly aligned.

The third and sixth categories are important because a system can confidently report “there is a split” while still either hallucinating the split or reading the wrong distinction.

## Known scope boundaries

This version is synthetic and intentionally low-dimensional. It is meant to test evaluation logic, not to model a specific empirical domain. The artifact is strongest as a benchmark for observer assumptions, query limits, feature access, closure/readout separation, and phase-label diagnostics; it should not be cited as evidence about real social, biological, or physical systems without an external validation layer.
