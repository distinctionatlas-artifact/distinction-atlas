"""Experiment runners for DistinctionAtlas."""

from __future__ import annotations

from typing import Iterable, List

import pandas as pd

from .generators import MECHANISMS, MechanismConfig, generate_trajectory
from .observers import ObserverConfig, default_observers, observe_trajectory


def run_grid(
    mechanisms: Iterable[str] = MECHANISMS,
    seeds: Iterable[int] = range(5),
    observers: Iterable[ObserverConfig] | None = None,
    n_steps: int = 120,
    split_time: int = 60,
) -> pd.DataFrame:
    """Run a mechanism x seed x observer grid."""
    observers = list(default_observers() if observers is None else observers)
    rows = []
    for mechanism in mechanisms:
        for seed in seeds:
            df = generate_trajectory(
                MechanismConfig(
                    mechanism=mechanism,
                    seed=int(seed),
                    n_steps=n_steps,
                    split_time=split_time,
                )
            )
            for obs in observers:
                rows.append(observe_trajectory(df, obs))
    return pd.DataFrame(rows)


def summarize_results(results: pd.DataFrame) -> pd.DataFrame:
    """Aggregate benchmark rows into reviewer-readable metrics."""
    metrics = (
        results.groupby(["mechanism", "observer"], as_index=False)
        .agg(
            readability_mean=("readability", "mean"),
            readability_std=("readability", "std"),
            ari_mean=("ari", "mean"),
            split_rate=("split_detected", "mean"),
            false_worldhood_rate=("false_worldhood", "mean"),
            hidden_collapse_rate=("hidden_collapse", "mean"),
            misread_regime_rate=("misread_regime", "mean"),
            n=("readability", "size"),
        )
        .sort_values(["mechanism", "observer"])
    )
    return metrics
