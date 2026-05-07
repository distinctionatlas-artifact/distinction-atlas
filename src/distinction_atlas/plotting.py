"""Plotting utilities for DistinctionAtlas."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


MECHANISM_ORDER = [
    "null_stationary",
    "manifest_split",
    "hidden_split",
    "edge_tension",
    "compression_trap",
    "feedback_closure",
]

OBSERVER_ORDER = [
    "single_manifest_low",
    "single_manifest_high",
    "audit_low",
    "audit_high",
    "tension_observer",
    "full_ecology",
]


def _ordered_present(values: Iterable[str], preferred: list[str]) -> list[str]:
    values = list(values)
    return [x for x in preferred if x in values] + sorted([x for x in values if x not in preferred])


def plot_readability_phase(results: pd.DataFrame, output_path: str | Path) -> Path:
    """Save a heatmap of interface-dependent regime readability."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    mechanisms = _ordered_present(results["mechanism"].unique(), MECHANISM_ORDER)
    observers = _ordered_present(results["observer"].unique(), OBSERVER_ORDER)
    pivot = (
        results.groupby(["mechanism", "observer"])["readability"]
        .mean()
        .unstack("observer")
        .reindex(index=mechanisms, columns=observers)
    )

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    im = ax.imshow(pivot.to_numpy(dtype=float), vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(np.arange(len(observers)))
    ax.set_yticks(np.arange(len(mechanisms)))
    ax.set_xticklabels(observers, rotation=35, ha="right")
    ax.set_yticklabels(mechanisms)
    ax.set_xlabel("Evaluation interface")
    ax.set_ylabel("Generative mechanism")
    ax.set_title("Regime readability is interface-dependent")

    for i in range(len(mechanisms)):
        for j in range(len(observers)):
            val = pivot.iloc[i, j]
            if np.isfinite(val):
                ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="mean readability")
    fig.subplots_adjust(left=0.12, right=0.92, top=0.88, bottom=0.24)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_error_modes(results: pd.DataFrame, output_path: str | Path) -> Path:
    """Save a bar chart showing the three main observer error modes."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["false_worldhood", "hidden_collapse", "misread_regime"]
    summary = (
        results.groupby("observer")[cols]
        .mean()
        .reindex(_ordered_present(results["observer"].unique(), OBSERVER_ORDER))
    )
    x = np.arange(summary.shape[0])
    width = 0.25

    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    ax.bar(x - width, summary["false_worldhood"], width, label="false regime readout")
    ax.bar(x, summary["hidden_collapse"], width, label="hidden collapse")
    ax.bar(x + width, summary["misread_regime"], width, label="misread regime")
    ax.set_xticks(x)
    ax.set_xticklabels(summary.index, rotation=35, ha="right")
    ax.set_ylabel("mean error rate")
    ax.set_title("Observer errors: false readout, collapse, and misreading")
    ax.legend()
    fig.subplots_adjust(left=0.12, right=0.92, top=0.88, bottom=0.24)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_blind_protocol_summary(summary: pd.DataFrame, output_path: str | Path) -> Path:
    """Save a compact blind-protocol summary chart.

    Bars show mean blind readability by observer.  Text annotations add the two
    failure modes that matter most for the benchmark: false regime readout and hidden
    collapse.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ordered = summary.set_index("observer").reindex(
        _ordered_present(summary["observer"].unique(), OBSERVER_ORDER)
    )
    x = np.arange(ordered.shape[0])

    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    ax.bar(x, ordered["blind_readability_mean"].to_numpy(dtype=float))
    ax.set_xticks(x)
    ax.set_xticklabels(ordered.index, rotation=35, ha="right")
    ax.set_ylim(0.0, 1.20)
    ax.set_ylabel("mean blind readability")
    ax.set_title("Blind generation--blind recognition protocol", pad=10)
    for i, (_, row) in enumerate(ordered.iterrows()):
        label = f"FR {row['false_worldhood_rate']:.2f}\nHC {row['hidden_collapse_rate']:.2f}"
        ax.text(i, min(float(row["blind_readability_mean"]) + 0.035, 1.12), label, ha="center", va="bottom", fontsize=8)
    fig.subplots_adjust(left=0.12, right=0.92, top=0.88, bottom=0.24)
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path
