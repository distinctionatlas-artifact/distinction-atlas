#!/usr/bin/env python3
"""Sweep query coverage and resource budget for audit observers.

This produces the phase diagram that makes the benchmark's central claim most
visually obvious: hidden distinctions become readable only in particular
coverage/resource regimes.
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

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))


def rel(path: str | Path) -> str:
    return str(Path(path).resolve().relative_to(REPO.resolve()))


from distinction_atlas.experiments import run_grid
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.observers import ObserverConfig


def plot_sweep(results: pd.DataFrame, mechanism: str, output_path: Path) -> Path:
    sub = results[results["mechanism"] == mechanism]
    pivot = (
        sub.groupby(["resource_budget", "query_coverage"])["readability"]
        .mean()
        .unstack("query_coverage")
        .sort_index()
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    im = ax.imshow(pivot.to_numpy(dtype=float), vmin=0, vmax=1, aspect="auto", origin="lower")
    ax.set_xticks(np.arange(pivot.shape[1]))
    ax.set_xticklabels([f"{c:.2f}" for c in pivot.columns])
    ax.set_yticks(np.arange(pivot.shape[0]))
    ax.set_yticklabels([f"{b:.2f}" for b in pivot.index])
    ax.set_xlabel("query coverage")
    ax.set_ylabel("resource budget")
    ax.set_title(f"Readability phase sweep: {mechanism}")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            ax.text(j, i, f"{pivot.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="mean readability")
    fig.subplots_adjust(left=0.10, right=0.92, top=0.88, bottom=0.15)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def main() -> None:
    out_dir = REPO / "outputs" / "phase_sweep"
    coverages = [0.20, 0.35, 0.50, 0.65, 0.80, 1.00]
    budgets = [0.34, 0.50, 1.00]
    observers = [
        ObserverConfig(
            name=f"audit_c{coverage:.2f}_b{budget:.2f}",
            feature_policy="audit",
            query_coverage=coverage,
            resource_budget=budget,
            detection_threshold=5.00,
        )
        for coverage in coverages
        for budget in budgets
    ]
    mechanisms = ["hidden_split", "compression_trap", "null_stationary"]
    print("running resource-query phase sweep", flush=True)
    frames = []
    for mechanism in mechanisms:
        print(f"sweeping mechanism: {mechanism}", flush=True)
        frames.append(run_grid(mechanisms=[mechanism], seeds=range(20), observers=observers))
    results = pd.concat(frames, ignore_index=True)
    print(f"phase sweep complete: {results.shape[0]} rows", flush=True)
    write_csv(out_dir / "phase_sweep_results.csv", results)
    figs = {}
    for mechanism in mechanisms:
        print(f"rendering sweep figure: {mechanism}", flush=True)
        figs[mechanism] = rel(plot_sweep(results, mechanism, out_dir / f"fig_phase_sweep_{mechanism}.png"))
    report = {
        "benchmark": "DistinctionAtlas",
        "mode": "phase_sweep",
        "mechanisms": mechanisms,
        "coverages": coverages,
        "resource_budgets": budgets,
        "n_rows": int(results.shape[0]),
        "outputs": {
            "results_csv": rel(out_dir / "phase_sweep_results.csv"),
            "figures": figs,
        },
    }
    write_json(out_dir / "phase_sweep_report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
