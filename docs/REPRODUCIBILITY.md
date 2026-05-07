# Reproducibility notes

## Determinism

All generators and observer query samplers use deterministic seeds. The scripts write reports containing seeds, mechanism lists, output paths, and row counts.

## Minimal environment

```text
Python >= 3.10
numpy >= 1.24
pandas >= 2.0
matplotlib >= 3.7
```

## Reproduction commands

```bash
python -u scripts/run_smoke_test.py
python -u scripts/reproduce_paper_figures.py
python -u scripts/run_blind_protocol.py
python -u scripts/run_phase_sweep.py
python -u scripts/validate_artifact.py
```

## Docker

```bash
docker build -t distinction-atlas .
docker run --rm -v "$PWD/outputs:/app/outputs" distinction-atlas
```

For the blind protocol:

```bash
docker run --rm -v "$PWD/outputs:/app/outputs" distinction-atlas python -u scripts/run_blind_protocol.py
```

## Expected v0.4.4 blind protocol numbers

The exact v0.4.4 observer-atlas run uses 48 challenges and 288 observer-challenge rows. The expected mean blind readability is approximately `0.8120`. The expected ecology gain of `full_ecology` over `single_manifest_high` is approximately `0.4131`.

These numbers may change if mechanism strengths, observer thresholds, or seeds are intentionally edited.
