#!/usr/bin/env python3
"""Run a small DistinctionAtlas smoke test.

This is the reviewer-facing fast path. It should complete quickly and produce
one CSV, one JSON summary, and one phase diagram.
"""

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


from distinction_atlas.experiments import run_grid, summarize_results
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.plotting import plot_readability_phase


def main() -> None:
    out_dir = REPO / "outputs" / "smoke"
    mechanisms = ["null_stationary", "manifest_split", "hidden_split", "compression_trap"]
    seeds = range(4)
    print("running smoke grid", flush=True)
    results = run_grid(mechanisms=mechanisms, seeds=seeds)
    print(f"smoke grid complete: {results.shape[0]} rows", flush=True)
    summary = summarize_results(results)

    write_csv(out_dir / "results.csv", results)
    write_csv(out_dir / "summary.csv", summary)
    print("writing smoke outputs", flush=True)
    plot_readability_phase(results, out_dir / "fig_readability_phase.png")
    print("smoke figure complete", flush=True)

    payload = {
        "benchmark": "DistinctionAtlas",
        "mode": "smoke",
        "n_rows": int(results.shape[0]),
        "mechanisms": mechanisms,
        "seeds": list(seeds),
        "observers": sorted(results["observer"].unique().tolist()),
        "mean_readability": float(results["readability"].mean()),
        "outputs": {
            "results_csv": rel(out_dir / "results.csv"),
            "summary_csv": rel(out_dir / "summary.csv"),
            "phase_figure": rel(out_dir / "fig_readability_phase.png"),
        },
    }
    write_json(out_dir / "summary.json", payload)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
