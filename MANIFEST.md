# DistinctionAtlas v0.4.4 Manifest

This package contains the anonymous executable artifact, paper source, generated outputs, validation reports, conventional baselines, stress checks, generator-family holdout, and a supplementary hybrid noisy-background demo.

## Quick commands

```bash
python -u scripts/validate_artifact.py
python -u scripts/run_smoke_test.py
python -u scripts/run_all.py
```

## File index

- `.github/workflows/ci.yml`
- `.gitignore`
- `ARTIFACT_CARD.md`
- `CITATION.cff`
- `Dockerfile`
- `FILES.txt`
- `LICENSE`
- `Makefile`
- `README.md`
- `REVIEWER_GUIDE.md`
- `configs/mechanisms/mvp_mechanisms.json`
- `configs/observers/mvp_observers.json`
- `configs/protocols/blind_generation_blind_recognition.json`
- `data/DATASET_CARD.md`
- `data/README.md`
- `data/generated/distinction_atlas_synthetic_v0_3.csv`
- `data/metadata/croissant.json`
- `docs/ANONYMIZATION_PLAN.md`
- `docs/ARTIFACT_CARD.md`
- `docs/CROISSANT_VALIDATION.md`
- `docs/FINAL_OPENREVIEW_UPLOAD_STEPS.md`
- `docs/OFFICIAL_ED_TRACK_ALIGNMENT.md`
- `docs/REPRODUCIBILITY.md`
- `docs/REVIEWER_QUICKSTART.md`
- `docs/SUBMISSION_FINAL_STEPS.md`
- `docs/protocol_card.md`
- `environment.yml`
- `outputs/baselines/baseline_report.json`
- `outputs/baselines/baseline_results.csv`
- `outputs/baselines/baseline_summary.csv`
- `outputs/baselines/paper_baseline_table.csv`
- `outputs/blind_protocol/blind_protocol_report.json`
- `outputs/blind_protocol/blind_results.csv`
- `outputs/blind_protocol/blind_summary.csv`
- `outputs/blind_protocol/challenge_labels_private_for_scoring.csv`
- `outputs/blind_protocol/challenge_table_observed.csv`
- `outputs/blind_protocol/fig_3_blind_protocol_summary.png`
- `outputs/blind_protocol/fig_4_blind_readability_phase.png`
- `outputs/full/fig_1_readability_phase.png`
- `outputs/full/fig_2_error_modes.png`
- `outputs/full/qualitative_checks.csv`
- `outputs/full/results.csv`
- `outputs/full/run_report.json`
- `outputs/full/summary.csv`
- `outputs/holdout/holdout_report.json`
- `outputs/holdout/holdout_results.csv`
- `outputs/holdout/holdout_summary.csv`
- `outputs/holdout/paper_holdout_table.csv`
- `outputs/hybrid_demo/fig_hybrid_demo.png`
- `outputs/hybrid_demo/hybrid_challenges.csv`
- `outputs/hybrid_demo/hybrid_report.json`
- `outputs/hybrid_demo/hybrid_results.csv`
- `outputs/hybrid_demo/hybrid_summary.csv`
- `outputs/phase_grammar/fig_1_archetypal_split_grammar.png`
- `outputs/phase_grammar/fig_2_interface_phase_map.png`
- `outputs/phase_grammar/fig_3_regime_overview.png`
- `outputs/phase_grammar/fig_4_observer_phase_outcomes.png`
- `outputs/phase_grammar/fig_appendix_latent_split_diagnostic.png`
- `outputs/phase_grammar/interface_sweep.csv`
- `outputs/phase_grammar/observer_phase_outcome_summary.csv`
- `outputs/phase_grammar/phase_grammar_report.json`
- `outputs/phase_grammar/phase_regime_table.csv`
- `outputs/phase_sweep/fig_phase_sweep_compression_trap.png`
- `outputs/phase_sweep/fig_phase_sweep_hidden_split.png`
- `outputs/phase_sweep/fig_phase_sweep_null_stationary.png`
- `outputs/phase_sweep/phase_sweep_report.json`
- `outputs/phase_sweep/phase_sweep_results.csv`
- `outputs/restyle_preflight_report.json`
- `outputs/run_all_report.json`
- `outputs/smoke/fig_readability_phase.png`
- `outputs/smoke/results.csv`
- `outputs/smoke/summary.csv`
- `outputs/smoke/summary.json`
- `outputs/stress_tests/audit_control_results.csv`
- `outputs/stress_tests/audit_control_summary.csv`
- `outputs/stress_tests/audit_noise_results.csv`
- `outputs/stress_tests/audit_noise_summary.csv`
- `outputs/stress_tests/paper_audit_control_table.csv`
- `outputs/stress_tests/paper_stress_table.csv`
- `outputs/stress_tests/stress_report.json`
- `outputs/stress_tests/threshold_sweep_results.csv`
- `outputs/stress_tests/threshold_sweep_summary.csv`
- `outputs/validation/qualitative_checks.csv`
- `outputs/validation/validation_error_modes.png`
- `outputs/validation/validation_readability_phase.png`
- `outputs/validation/validation_report.json`
- `outputs/validation/validation_results.csv`
- `outputs/validation/validation_summary.csv`
- `paper/abstract.md`
- `paper/abstract_openreview.txt`
- `paper/checklist_distinctionatlas.tex`
- `paper/figure_captions.md`
- `paper/main.pdf`
- `paper/main.tex`
- `paper/neurips_2026.sty`
- `paper/openreview_abstract.txt`
- `paper/openreview_fields_v0_4_4.md`
- `pyproject.toml`
- `requirements.txt`
- `scripts/check_submission_ready.py`
- `scripts/generate_dataset_snapshot.py`
- `scripts/reproduce_paper_figures.py`
- `scripts/run_all.py`
- `scripts/run_baselines.py`
- `scripts/run_blind_protocol.py`
- `scripts/run_holdout.py`
- `scripts/run_hybrid_demo.py`
- `scripts/run_phase_grammar.py`
- `scripts/run_phase_sweep.py`
- `scripts/run_smoke_test.py`
- `scripts/run_stress_tests.py`
- `scripts/set_review_urls.py`
- `scripts/validate_artifact.py`
- `src/distinction_atlas/__init__.py`
- `src/distinction_atlas/diagnostics.py`
- `src/distinction_atlas/experiments.py`
- `src/distinction_atlas/generators.py`
- `src/distinction_atlas/io.py`
- `src/distinction_atlas/metrics.py`
- `src/distinction_atlas/observers.py`
- `src/distinction_atlas/phase_grammar.py`
- `src/distinction_atlas/plotting.py`
- `src/distinction_atlas/protocols.py`
- `tests/test_phase_grammar.py`
- `tests/test_smoke.py`
