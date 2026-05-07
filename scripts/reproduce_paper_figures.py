#!/usr/bin/env python3
"""Reproduce the initial DistinctionAtlas paper figures."""

from __future__ import annotations

import os

# Keep tiny SVD/linear-algebra calls from spawning many BLAS threads in
# reviewer containers. This avoids slowdowns/OOM in phase-sweep runs.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/distinction-atlas-matplotlib")

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))


def rel(path: str | Path) -> str:
    return str(Path(path).resolve().relative_to(REPO.resolve()))


from distinction_atlas.diagnostics import checks_to_frame, qualitative_checks, all_passed
from distinction_atlas.experiments import run_grid, summarize_results
from distinction_atlas.generators import MECHANISMS
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.plotting import plot_error_modes, plot_readability_phase


def main() -> None:
    out_dir = REPO / "outputs" / "full"
    seeds = range(12)
    print("running full mechanism-observer grid", flush=True)
    results = run_grid(mechanisms=MECHANISMS, seeds=seeds)
    print(f"full grid complete: {results.shape[0]} rows", flush=True)
    summary = summarize_results(results)

    checks = qualitative_checks(summary)
    checks_df = checks_to_frame(checks)

    write_csv(out_dir / "results.csv", results)
    write_csv(out_dir / "summary.csv", summary)
    write_csv(out_dir / "qualitative_checks.csv", checks_df)
    print("rendering full figures", flush=True)
    fig_phase = plot_readability_phase(results, out_dir / "fig_1_readability_phase.png")
    fig_errors = plot_error_modes(results, out_dir / "fig_2_error_modes.png")
    print("full figures complete", flush=True)

    payload = {
        "benchmark": "DistinctionAtlas",
        "mode": "full_initial",
        "n_rows": int(results.shape[0]),
        "mechanisms": list(MECHANISMS),
        "seeds": list(seeds),
        "observers": sorted(results["observer"].unique().tolist()),
        "mean_readability": float(results["readability"].mean()),
        "mean_false_regime_readout": float(results["false_worldhood"].mean()),
        "mean_hidden_collapse": float(results["hidden_collapse"].mean()),
        "mean_misread_regime": float(results["misread_regime"].mean()),
        "qualitative_checks_passed": bool(all_passed(checks)),
        "outputs": {
            "results_csv": rel(out_dir / "results.csv"),
            "summary_csv": rel(out_dir / "summary.csv"),
            "qualitative_checks_csv": rel(out_dir / "qualitative_checks.csv"),
            "fig_1": rel(fig_phase),
            "fig_2": rel(fig_errors),
        },
    }
    write_json(out_dir / "run_report.json", payload)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
