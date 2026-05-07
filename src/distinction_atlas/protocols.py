"""Reviewer-facing evaluation protocols for DistinctionAtlas.

The core grid in :mod:`distinction_atlas.experiments` already evaluates
observer/generator pairs.  This module adds the protocol layer that a benchmark
paper needs: challenge construction, label hiding, blind recognition, and
aggregate diagnostics that separate false split claims from hidden collapses.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

import numpy as np
import pandas as pd

from .generators import MECHANISMS, MechanismConfig, generate_trajectory
from .observers import ObserverConfig, default_observers, observe_trajectory


VISIBLE_COLUMNS: List[str] = [
    "challenge_id",
    "t",
    "x",
    "y",
    "z",
    "tension",
]

PRIVATE_COLUMNS: List[str] = [
    "challenge_id",
    "mechanism",
    "data_seed",
    "true_has_split",
    "split_time",
]


@dataclass(frozen=True)
class BlindProtocolConfig:
    """Configuration for the blind generation--blind recognition protocol.

    The generated observed table deliberately removes mechanism names and latent
    labels.  Observers receive only feature streams and a challenge id.  Private
    labels are retained only for scoring after recognition has completed.
    """

    mechanisms: tuple[str, ...] = tuple(MECHANISMS)
    seeds: tuple[int, ...] = tuple(range(8))
    n_steps: int = 120
    split_time: int = 60
    shuffle_seed: int = 991


def make_blind_challenges(cfg: BlindProtocolConfig = BlindProtocolConfig()) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create observed, private-label, and full challenge tables.

    Returns:
        observed: reviewer-facing challenge table with no labels.
        private: one row per challenge containing labels for scoring.
        full: internal table retaining labels so deterministic scoring can be
            reproduced exactly.
    """
    rows = []
    private_rows = []
    challenge_number = 0
    for mechanism in cfg.mechanisms:
        if mechanism not in MECHANISMS:
            raise ValueError(f"Unknown mechanism {mechanism!r}. Known: {MECHANISMS}")
        for seed in cfg.seeds:
            challenge_id = f"ch-{challenge_number:04d}"
            df = generate_trajectory(
                MechanismConfig(
                    mechanism=mechanism,
                    seed=int(seed),
                    n_steps=cfg.n_steps,
                    split_time=cfg.split_time,
                )
            ).copy()
            df["challenge_id"] = challenge_id
            df["data_seed"] = int(seed)
            true_has_split = int(df.loc[df["split_active"] == 1, "true_regime"].nunique() > 1)
            private_rows.append(
                {
                    "challenge_id": challenge_id,
                    "mechanism": mechanism,
                    "data_seed": int(seed),
                    "true_has_split": true_has_split,
                    "split_time": cfg.split_time,
                }
            )
            rows.append(df)
            challenge_number += 1

    full = pd.concat(rows, ignore_index=True)
    private = pd.DataFrame(private_rows)

    # Shuffle challenge order at the challenge level, not within a trajectory.
    rng = np.random.default_rng(cfg.shuffle_seed)
    order = private["challenge_id"].to_numpy()
    rng.shuffle(order)
    order_rank = {cid: i for i, cid in enumerate(order)}
    full["challenge_order"] = full["challenge_id"].map(order_rank).astype(int)
    private["challenge_order"] = private["challenge_id"].map(order_rank).astype(int)
    full = full.sort_values(["challenge_order", "t"]).reset_index(drop=True)
    private = private.sort_values("challenge_order").reset_index(drop=True)

    observed = full[VISIBLE_COLUMNS].copy()
    return observed, private[PRIVATE_COLUMNS + ["challenge_order"]], full


def run_blind_recognition(
    full_challenges: pd.DataFrame,
    observers: Iterable[ObserverConfig] | None = None,
    progress_every: int = 0,
) -> pd.DataFrame:
    """Run observers over a blind challenge table and score after the fact.

    The observer function uses only configured features for recognition; labels
    in ``full_challenges`` are used only to compute post-hoc metrics.
    """
    observers = list(default_observers() if observers is None else observers)
    rows = []
    n_done = 0
    for challenge_id, df in full_challenges.groupby("challenge_id", sort=False):
        df = df.copy()
        for observer in observers:
            row = observe_trajectory(df, observer)
            row["challenge_id"] = str(challenge_id)
            row["challenge_order"] = int(df["challenge_order"].iloc[0]) if "challenge_order" in df else -1
            rows.append(row)
        n_done += 1
        if progress_every and n_done % progress_every == 0:
            print(f"scored {n_done} blind challenges", flush=True)
    return pd.DataFrame(rows).sort_values(["challenge_order", "observer"]).reset_index(drop=True)


def summarize_blind_protocol(results: pd.DataFrame) -> pd.DataFrame:
    """Aggregate blind protocol results into submission-facing diagnostics."""
    if results.empty:
        raise ValueError("results must not be empty")
    grouped = results.groupby("observer", as_index=False).agg(
        blind_readability_mean=("readability", "mean"),
        blind_readability_std=("readability", "std"),
        split_call_rate=("split_detected", "mean"),
        false_worldhood_rate=("false_worldhood", "mean"),
        hidden_collapse_rate=("hidden_collapse", "mean"),
        mean_ari=("ari", "mean"),
        n_challenges=("challenge_id", "nunique"),
    )

    # Two protocol-level rates that are easier to state in the abstract.
    has_split = results[results["true_has_split"] == 1]
    no_split = results[results["true_has_split"] == 0]
    rescue = has_split.groupby("observer")["split_detected"].mean().rename("split_rescue_rate")
    calm = (1.0 - no_split.groupby("observer")["split_detected"].mean()).rename("null_rejection_rate")
    grouped = grouped.merge(rescue, on="observer", how="left").merge(calm, on="observer", how="left")
    grouped["split_rescue_rate"] = grouped["split_rescue_rate"].fillna(0.0)
    grouped["null_rejection_rate"] = grouped["null_rejection_rate"].fillna(0.0)
    return grouped.sort_values("blind_readability_mean", ascending=False).reset_index(drop=True)


def ecology_gain(results: pd.DataFrame, baseline: str = "single_manifest_high", reference: str = "full_ecology") -> float:
    """Mean readability gain of the reference ecology over a baseline observer."""
    means = results.groupby("observer")["readability"].mean()
    if baseline not in means or reference not in means:
        return float("nan")
    return float(means.loc[reference] - means.loc[baseline])
