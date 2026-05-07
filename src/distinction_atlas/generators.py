"""Synthetic regime generators for DistinctionAtlas.

Each generator emits one trajectory as a tabular record.  The point is not to
simulate a domain; it is to create controlled cases where a latent distinction
is visible, hidden, compressible, or falsely induced depending on the observer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

import numpy as np
import pandas as pd


MECHANISMS: List[str] = [
    "null_stationary",
    "manifest_split",
    "hidden_split",
    "edge_tension",
    "compression_trap",
    "feedback_closure",
]


@dataclass(frozen=True)
class MechanismConfig:
    mechanism: str
    n_steps: int = 120
    split_time: int = 60
    seed: int = 0
    noise: float = 0.45
    manifest_strength: float = 2.0
    hidden_strength: float = 3.6
    tension_strength: float = 1.4
    feedback_strength: float = 1.2

    def validate(self) -> None:
        if self.mechanism not in MECHANISMS:
            raise ValueError(f"Unknown mechanism '{self.mechanism}'. Known: {MECHANISMS}")
        if not 10 <= self.split_time < self.n_steps:
            raise ValueError("split_time must be at least 10 and smaller than n_steps")
        if self.noise <= 0:
            raise ValueError("noise must be positive")


def _branch_sequence(t: np.ndarray, split_time: int, rng: np.random.Generator) -> np.ndarray:
    """Create a nontrivial deterministic-ish post-split branch sequence."""
    phase = 0.22 * (t - split_time) + rng.normal(0.0, 0.30, size=t.shape[0])
    raw = np.sin(phase) + 0.35 * rng.normal(size=t.shape[0])
    branch = (raw > 0).astype(int)
    branch[t < split_time] = 0
    return branch


def generate_trajectory(cfg: MechanismConfig) -> pd.DataFrame:
    """Generate a single controlled trajectory.

    Columns:
        t: time index.
        true_regime: latent regime label. For no-split mechanisms this is all 0.
        split_active: whether the benchmark considers a split possible at this time.
        x, y: manifest observables.
        z: hidden/audit observable.
        tension: edge or pre-commitment signal.
    """
    cfg.validate()
    rng = np.random.default_rng(cfg.seed)
    t = np.arange(cfg.n_steps)
    split_active = t >= cfg.split_time
    branch = _branch_sequence(t, cfg.split_time, rng)
    sign = np.where(branch == 1, 1.0, -1.0)
    sign[t < cfg.split_time] = 0.0

    # Common low-frequency substrate shared by all mechanisms. This prevents the
    # task from collapsing into trivial i.i.d. Gaussian clusters.
    base_x = 0.45 * np.sin(t / 9.0) + 0.20 * np.cos(t / 17.0)
    base_y = 0.35 * np.cos(t / 11.0) + 0.15 * np.sin(t / 23.0)
    base_z = 0.20 * np.sin(t / 7.0)
    x = base_x + rng.normal(0.0, cfg.noise, size=cfg.n_steps)
    y = base_y + rng.normal(0.0, cfg.noise, size=cfg.n_steps)
    z = base_z + rng.normal(0.0, cfg.noise, size=cfg.n_steps)
    tension = np.maximum(0.0, (t - (cfg.split_time - 28)) / 28.0)
    tension = np.minimum(tension, 1.0) + rng.normal(0.0, cfg.noise * 0.20, size=cfg.n_steps)

    true_regime = np.zeros(cfg.n_steps, dtype=int)

    if cfg.mechanism == "null_stationary":
        # No stable latent split. Tension is nuisance drift, not a true branch.
        branch[:] = 0
        sign[:] = 0.0
        true_regime[:] = 0
        tension = 0.25 * np.sin(t / 13.0) + rng.normal(0.0, cfg.noise * 0.25, size=cfg.n_steps)

    elif cfg.mechanism == "manifest_split":
        true_regime = branch.copy()
        x += sign * cfg.manifest_strength
        y += sign * cfg.manifest_strength * 0.55
        z += sign * cfg.hidden_strength * 0.25

    elif cfg.mechanism == "hidden_split":
        true_regime = branch.copy()
        # The manifest stream remains almost unchanged; the latent branch is
        # only accessible to an audit-capable observer.
        x += sign * cfg.manifest_strength * 0.05
        y += sign * cfg.manifest_strength * 0.03
        z += sign * cfg.hidden_strength

    elif cfg.mechanism == "edge_tension":
        true_regime = branch.copy()
        x += sign * cfg.manifest_strength * 0.65
        y += sign * cfg.manifest_strength * 0.35
        z += sign * cfg.hidden_strength * 0.35
        tension += split_active.astype(float) * cfg.tension_strength * 0.35

    elif cfg.mechanism == "compression_trap":
        true_regime = branch.copy()
        # Weak manifest evidence plus strong hidden evidence: this tests whether
        # a low-resource observer falsely compresses two regimes into one.
        x += sign * cfg.manifest_strength * 0.25
        y += sign * cfg.manifest_strength * 0.15
        z += sign * cfg.hidden_strength * 1.15
        tension += sign * cfg.tension_strength * 0.15

    elif cfg.mechanism == "feedback_closure":
        true_regime = branch.copy()
        # A positive feedback channel creates an apparent closure once the split
        # has begun. Observers with feedback/tension access see a stronger split;
        # manifest-only observers can confuse feedback artifacts with true regime.
        feedback = np.zeros_like(t, dtype=float)
        for i in range(1, cfg.n_steps):
            feedback[i] = 0.82 * feedback[i - 1] + 0.18 * sign[i] * split_active[i]
        x += sign * cfg.manifest_strength * 0.45 + feedback * cfg.feedback_strength
        y += sign * cfg.manifest_strength * 0.30 + feedback * cfg.feedback_strength * 0.40
        z += sign * cfg.hidden_strength * 0.80
        tension += np.abs(feedback) * cfg.tension_strength

    df = pd.DataFrame(
        {
            "t": t,
            "true_regime": true_regime.astype(int),
            "split_active": split_active.astype(int),
            "x": x,
            "y": y,
            "z": z,
            "tension": tension,
        }
    )
    df["mechanism"] = cfg.mechanism
    df["seed"] = cfg.seed
    df["run_id"] = f"{cfg.mechanism}-{cfg.seed}"
    return df


def generate_suite(
    mechanisms: Iterable[str] = MECHANISMS,
    seeds: Iterable[int] = range(5),
    n_steps: int = 120,
    split_time: int = 60,
) -> pd.DataFrame:
    """Generate a concatenated suite of trajectories."""
    frames = []
    for mechanism in mechanisms:
        for seed in seeds:
            frames.append(
                generate_trajectory(
                    MechanismConfig(
                        mechanism=mechanism,
                        seed=int(seed),
                        n_steps=n_steps,
                        split_time=split_time,
                    )
                )
            )
    return pd.concat(frames, ignore_index=True)
