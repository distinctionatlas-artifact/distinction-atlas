"""Phase-grammar diagnostics for DistinctionAtlas v0.4.

This module adds a compact closure/readout layer on top of the original
observer-atlas benchmark.  It is intentionally synthetic and inspectable: the
point is to separate visible readout, closure separation, and persistent
manifestation as different evaluation events.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple
import warnings

warnings.filterwarnings("ignore", message="This figure includes Axes that are not compatible with tight_layout.*")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
import numpy as np
import pandas as pd


TAU_D = 0.12
TAU_K = 0.18
TAU_P = 0.55
DEFAULT_T = 220

# Consistent palette anchored on the archetypal split-grammar figure.
BLUE = "#1f77b4"
ORANGE = "#ff7f0e"
GREEN = "#2ca02c"
GRAY = "#bdbdbd"
DARK_GRAY = "#4d4d4d"
LIGHT_GRAY = "#efefef"
BROWN = "#8c564b"
SOFT_BLUE = "#9ecae1"
SOFT_GREEN = "#a1d99b"

MANIFEST_CMAP = LinearSegmentedColormap.from_list(
    "manifest_tone", [LIGHT_GRAY, SOFT_BLUE, BLUE, SOFT_GREEN, GREEN]
)
ENTROPY_CMAP = LinearSegmentedColormap.from_list(
    "entropy_tone", [LIGHT_GRAY, "#fdd0a2", ORANGE]
)
TIME_CMAP = LinearSegmentedColormap.from_list(
    "time_tone", [LIGHT_GRAY, SOFT_BLUE, BLUE, GREEN]
)


@dataclass(frozen=True)
class PhaseTrace:
    """One synthetic two-patch closure/readout trace."""

    scenario: str
    t: np.ndarray
    x_a: np.ndarray
    x_b: np.ndarray
    x_base: np.ndarray
    raw_diff: np.ndarray
    d_obs: np.ndarray
    k_gap: np.ndarray
    p_manifest: np.ndarray
    phase_label: str
    t_d: float
    t_k: float
    t_m: float

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "scenario": self.scenario,
                "t": self.t,
                "x_a": self.x_a,
                "x_b": self.x_b,
                "x_base": self.x_base,
                "raw_diff": self.raw_diff,
                "D_obs": self.d_obs,
                "K_gap": self.k_gap,
                "P_manifest": self.p_manifest,
                "phase_label": self.phase_label,
                "t_D": self.t_d,
                "t_K": self.t_k,
                "t_M": self.t_m,
            }
        )


def _sigmoid(x: np.ndarray | float) -> np.ndarray | float:
    return 1.0 / (1.0 + np.exp(-x))


def _moving_average(x: np.ndarray, width: int) -> np.ndarray:
    width = max(1, int(width))
    if width == 1:
        return np.asarray(x, dtype=float).copy()
    pad = width // 2
    xp = np.pad(np.asarray(x, dtype=float), (pad, pad), mode="edge")
    kernel = np.ones(width, dtype=float) / float(width)
    y = np.convolve(xp, kernel, mode="valid")
    if y.shape[0] > x.shape[0]:
        y = y[: x.shape[0]]
    return y


def observe_difference(raw: np.ndarray, stride: int = 1, smoothing: int = 3, alpha: float = 1.0) -> np.ndarray:
    """Apply a simple measurement-compression operator to raw difference.

    The operator smooths the raw signal, sparsely samples it with the requested
    stride, interpolates it back to the full time grid, and applies a mild
    nonlinearity.  Different stride/smoothing pairs can therefore expose,
    suppress, or alias the same closure-supported split.
    """
    raw = np.asarray(raw, dtype=float)
    t = np.arange(raw.shape[0])
    smoothed = _moving_average(raw, smoothing)
    stride = max(1, int(stride))
    idx = np.arange(0, raw.shape[0], stride)
    if idx[-1] != raw.shape[0] - 1:
        idx = np.append(idx, raw.shape[0] - 1)
    sampled = smoothed[idx]
    interp = np.interp(t, idx, sampled)
    return np.maximum(interp, 0.0) ** float(alpha)


def persistent_evidence(d_obs: np.ndarray, window: int = 24, tau_d: float = TAU_D) -> np.ndarray:
    hits = (np.asarray(d_obs) >= tau_d).astype(float)
    return _moving_average(hits, window)


def crossing_time(x: np.ndarray, threshold: float) -> float:
    idx = np.flatnonzero(np.asarray(x) >= threshold)
    return float(idx[0]) if idx.size else float("inf")


def classify_phase(d_obs: np.ndarray, k_gap: np.ndarray, p_manifest: np.ndarray) -> str:
    k_high = float(np.max(k_gap)) >= TAU_K
    d_high = float(np.max(d_obs)) >= TAU_D
    p_high = float(np.max(p_manifest)) >= TAU_P
    if not k_high and not d_high:
        return "same-regime"
    if not k_high and d_high:
        return "surface-only"
    if k_high and not p_high:
        return "latent-split"
    if k_high and p_high:
        strength = max(float(np.max(k_gap)), float(np.max(d_obs)))
        return "manifest+" if strength >= 0.45 else "manifest-split"
    return "unclassified"


def _base_signal(t: np.ndarray) -> np.ndarray:
    return 0.20 + 0.80 * _sigmoid((t - 90.0) / 10.0)


def _noise(rng: np.random.Generator, n: int, scale: float = 0.008) -> np.ndarray:
    return rng.normal(0.0, scale, size=n)


def raw_scenario(scenario: str, seed: int = 0, n_steps: int = DEFAULT_T) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return t, x_a, x_b, base, K_gap before observation."""
    rng = np.random.default_rng(seed)
    t = np.arange(n_steps)
    base = _base_signal(t)
    gate = _sigmoid((t - 82.0) / 8.0)
    late_gate = _sigmoid((t - 100.0) / 7.0)

    if scenario == "Q0_same":
        diff = 0.010 + 0.006 * np.sin(t / 8.0) + _noise(rng, n_steps, 0.004)
        k_gap = 0.015 + 0.004 * np.sin(t / 31.0) + _noise(rng, n_steps, 0.002)
    elif scenario == "Q1_surface_only":
        spike1 = 0.19 * np.exp(-0.5 * ((t - 43.0) / 8.0) ** 2)
        spike2 = 0.18 * np.exp(-0.5 * ((t - 113.0) / 9.0) ** 2)
        small_tail = 0.04 * np.exp(-0.5 * ((t - 168.0) / 4.0) ** 2)
        diff = 0.010 + spike1 + spike2 + small_tail + _noise(rng, n_steps, 0.006)
        k_gap = 0.020 + 0.015 * _sigmoid((t - 130.0) / 32.0) + _noise(rng, n_steps, 0.002)
    elif scenario == "Q2_latent":
        # Closure becomes strong, while the visible channel is sparse/oscillatory.
        oscillatory = (np.sin(2.0 * np.pi * t / 14.0) ** 2) ** 3
        diff = gate * (0.018 + 0.255 * oscillatory) + _noise(rng, n_steps, 0.005)
        k_gap = 0.012 + 0.300 * _sigmoid((t - 74.0) / 7.5) + _noise(rng, n_steps, 0.001)
    elif scenario == "Q3_manifest":
        sustained = 0.26 * late_gate
        ripple = 0.035 * np.sin(2.0 * np.pi * t / 18.0) * late_gate
        diff = 0.010 + sustained + ripple + _noise(rng, n_steps, 0.006)
        k_gap = 0.018 + 0.340 * _sigmoid((t - 68.0) / 8.0) + _noise(rng, n_steps, 0.001)
    elif scenario == "Q3b_manifest_complement":
        sustained = 0.42 * late_gate
        ripple = 0.055 * np.sin(2.0 * np.pi * t / 18.0) * late_gate
        diff = 0.012 + sustained + ripple + _noise(rng, n_steps, 0.006)
        k_gap = 0.018 + 0.460 * _sigmoid((t - 62.0) / 8.0) + _noise(rng, n_steps, 0.001)
    else:
        raise ValueError(f"Unknown phase scenario {scenario!r}")

    diff = np.maximum(diff, 0.0)
    k_gap = np.maximum(k_gap, 0.0)
    # Split the raw difference symmetrically around the base trajectory.
    x_a = base + 0.5 * diff + _noise(rng, n_steps, 0.003)
    x_b = base - 0.5 * diff + _noise(rng, n_steps, 0.003)
    return t, x_a, x_b, base, k_gap


def make_phase_trace(
    scenario: str,
    seed: int = 0,
    n_steps: int = DEFAULT_T,
    stride: int | None = None,
    smoothing: int | None = None,
    window: int = 24,
) -> PhaseTrace:
    t, x_a, x_b, base, k_gap = raw_scenario(scenario, seed=seed, n_steps=n_steps)
    raw_diff = np.abs(x_a - x_b)
    # Default interface deliberately makes Q2 latent while leaving Q3 manifest.
    if stride is None:
        stride = 14 if scenario == "Q2_latent" else 1
    if smoothing is None:
        smoothing = 3 if scenario == "Q2_latent" else 3
    d_obs = observe_difference(raw_diff, stride=stride, smoothing=smoothing, alpha=1.0)
    p_manifest = persistent_evidence(d_obs, window=window, tau_d=TAU_D)
    label = classify_phase(d_obs, k_gap, p_manifest)
    t_d = crossing_time(d_obs, TAU_D)
    t_k = crossing_time(k_gap, TAU_K)
    # Manifest time is nested: persistent visibility only counts after closure crosses.
    nested = p_manifest.copy()
    nested[t < (t_k if np.isfinite(t_k) else n_steps + 1)] = 0.0
    t_m = crossing_time(nested, TAU_P)
    return PhaseTrace(scenario, t, x_a, x_b, base, raw_diff, d_obs, k_gap, p_manifest, label, t_d, t_k, t_m)


def make_regime_table(seeds: Iterable[int] = range(8)) -> pd.DataFrame:
    frames = []
    for scenario in ["Q0_same", "Q1_surface_only", "Q2_latent", "Q3_manifest", "Q3b_manifest_complement"]:
        for seed in seeds:
            tr = make_phase_trace(scenario, seed=seed)
            frames.append(
                {
                    "scenario": scenario,
                    "seed": seed,
                    "phase_label": tr.phase_label,
                    "D_obs_max": float(np.max(tr.d_obs)),
                    "K_gap_max": float(np.max(tr.k_gap)),
                    "P_manifest_max": float(np.max(tr.p_manifest)),
                    "t_D": tr.t_d,
                    "t_K": tr.t_k,
                    "t_M": tr.t_m,
                }
            )
    return pd.DataFrame(frames)


def interface_sweep(
    seeds: Iterable[int] = range(24),
    strides: Iterable[int] = (1, 2, 4, 6, 8, 10, 14),
    smoothings: Iterable[int] = (1, 3, 5, 7, 9),
) -> pd.DataFrame:
    rows = []
    for stride in strides:
        for smoothing in smoothings:
            for seed in seeds:
                # Use seed-dependent phase offset via the RNG noise in the raw scenario.
                tr = make_phase_trace("Q2_latent", seed=int(seed), stride=int(stride), smoothing=int(smoothing))
                rows.append(
                    {
                        "stride": int(stride),
                        "smoothing": int(smoothing),
                        "seed": int(seed),
                        "phase_label": tr.phase_label,
                        "manifest": int(tr.phase_label in {"manifest-split", "manifest+"}),
                        "D_obs_max": float(np.max(tr.d_obs)),
                        "K_gap_max": float(np.max(tr.k_gap)),
                        "P_manifest_max": float(np.max(tr.p_manifest)),
                    }
                )
    return pd.DataFrame(rows)


def add_phase_outcome(results: pd.DataFrame, ari_threshold: float = 0.5) -> pd.DataFrame:
    df = results.copy()

    def outcome(row: pd.Series) -> str:
        support = bool(row["true_has_split"])
        readout = bool(row["split_detected"])
        ari = float(row.get("ari", 0.0))
        if not support and not readout:
            return "same-rejected"
        if not support and readout:
            return "phantom"
        if support and not readout:
            return "latent-hidden"
        if support and ari >= ari_threshold:
            return "manifest-readable"
        return "misread-partial"

    df["phase_outcome"] = df.apply(outcome, axis=1)
    return df


def phase_outcome_summary(results: pd.DataFrame) -> pd.DataFrame:
    df = add_phase_outcome(results)
    counts = df.groupby(["observer", "phase_outcome"]).size().rename("n").reset_index()
    totals = counts.groupby("observer")["n"].transform("sum")
    counts["fraction"] = counts["n"] / totals
    return counts


def plot_archetypal_split_grammar(output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scenarios = ["Q1_surface_only", "Q2_latent", "Q3_manifest"]
    titles = ["Q1 surface-only", "Q2 latent split", "Q3 manifest split"]
    traces = [make_phase_trace(s, seed=3) for s in scenarios]

    fig = plt.figure(figsize=(13.5, 7.0))
    outer = GridSpec(1, 3, figure=fig, wspace=0.28)
    for i, (tr, title) in enumerate(zip(traces, titles)):
        gs = GridSpecFromSubplotSpec(2, 1, subplot_spec=outer[i], height_ratios=[4.0, 0.9], hspace=0.08)
        ax = fig.add_subplot(gs[0])
        ax_strip = fig.add_subplot(gs[1], sharex=ax)
        k_norm = tr.k_gap / TAU_K
        d_norm = tr.d_obs / TAU_D
        p_norm = tr.p_manifest / TAU_P
        ax.plot(tr.t, k_norm, label=r"$K_{gap}/\tau_K$", lw=1.8)
        ax.plot(tr.t, d_norm, label=r"$D_{obs}/\tau_D$", lw=1.8)
        ax.plot(tr.t, p_norm, label=r"$P_D/\tau_P$", lw=1.8)
        ax.axhline(1.0, color="0.35", ls="--", lw=1.0)
        for time, ls in [(tr.t_d, "--"), (tr.t_k, ":"), (tr.t_m, "-.")]:
            if np.isfinite(time):
                ax.axvline(time, ls=ls, lw=1.0)
        ax.set_title(title, fontsize=12)
        ax.set_ylim(-0.05, 2.05 if i < 2 else 4.2)
        ax.grid(alpha=0.25)
        if i == 0:
            ax.set_ylabel("threshold-normalized evidence")
        plt.setp(ax.get_xticklabels(), visible=False)

        # Regime strip: show the realized phase after the relevant crossing.
        ax_strip.set_yticks([])
        ax_strip.set_xlabel("time")
        ax_strip.set_ylim(0, 1)
        ax_strip.axhspan(0, 1, color="0.92")
        if tr.phase_label == "surface-only" and np.isfinite(tr.t_d):
            ax_strip.axvspan(tr.t_d, tr.t[-1], alpha=0.55)
        elif tr.phase_label == "latent-split" and np.isfinite(tr.t_k):
            ax_strip.axvspan(tr.t_k, tr.t[-1], alpha=0.55)
        elif tr.phase_label.startswith("manifest") and np.isfinite(tr.t_m):
            ax_strip.axvspan(tr.t_k, tr.t_m, alpha=0.25)
            ax_strip.axvspan(tr.t_m, tr.t[-1], alpha=0.55)
        for time, ls in [(tr.t_d, "--"), (tr.t_k, ":"), (tr.t_m, "-.")]:
            if np.isfinite(time):
                ax_strip.axvline(time, ls=ls, lw=1.0)
        ax_strip.text(0.02, 0.50, tr.phase_label, transform=ax_strip.transAxes, va="center", fontsize=9)

    handles, labels = fig.axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.01), frameon=False)
    fig.suptitle("Archetypal split grammar: visible readout, closure, and persistence are non-equivalent", fontsize=13)
    fig.subplots_adjust(left=0.055, right=0.99, top=0.90, bottom=0.12)
    fig.savefig(output_path, dpi=190, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_regime_overview(output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scenarios = ["Q0_same", "Q1_surface_only", "Q2_latent", "Q3_manifest", "Q3b_manifest_complement"]
    names = ["Q0 same regime", "Q1 surface-only", "Q2 latent split", "Q3 manifest split", "Q3b manifest complement"]
    traces = [make_phase_trace(s, seed=4) for s in scenarios]

    fig, axes = plt.subplots(len(traces), 3, figsize=(12.4, 13.0))
    for r, (tr, name) in enumerate(zip(traces, names)):
        ax = axes[r, 0]
        ax.plot(tr.t, tr.x_a, lw=1.2, label="patch A", color=BLUE)
        ax.plot(tr.t, tr.x_b, lw=1.2, label="patch B", color=ORANGE)
        ax.plot(tr.t, tr.x_base, lw=1.2, label="base", color=GREEN)
        ax.set_title(name, fontsize=10)
        ax.grid(alpha=0.2)
        if r == len(traces) - 1:
            ax.set_xlabel("time")
        if r == 0:
            ax.legend(fontsize=7, ncol=3, frameon=False)

        ax = axes[r, 1]
        ax.plot(tr.t, tr.d_obs, lw=1.2, label=r"$D_{obs}$", color=ORANGE)
        ax.plot(tr.t, tr.k_gap, lw=1.5, label=r"$K_{gap}$", color=BLUE)
        ax.plot(tr.t, tr.p_manifest * TAU_D, lw=1.3, label=r"$P_D$ scaled", color=GREEN)
        ax.axhline(TAU_D, ls="--", lw=0.8, color=ORANGE)
        ax.axhline(TAU_K, ls=":", lw=0.8, color=BLUE)
        ax.set_title("readout + closure gap", fontsize=10)
        ax.grid(alpha=0.2)
        if r == len(traces) - 1:
            ax.set_xlabel("time")
        if r == 0:
            ax.legend(fontsize=7, ncol=3, frameon=False)

        ax = axes[r, 2]
        sc = ax.scatter(tr.d_obs, tr.k_gap, c=tr.t, s=8, cmap=TIME_CMAP)
        ax.axvline(TAU_D, ls="--", lw=0.8, color=ORANGE)
        ax.axhline(TAU_K, ls=":", lw=0.8, color=BLUE)
        ax.set_xlim(-0.01, max(0.50, float(np.max(tr.d_obs)) * 1.15))
        ax.set_ylim(-0.01, max(0.38, float(np.max(tr.k_gap)) * 1.12))
        ax.set_title("phase trajectory", fontsize=10)
        ax.grid(alpha=0.2)
        if r == len(traces) - 1:
            ax.set_xlabel(r"$D_{obs}$")
        ax.set_ylabel(r"$K_{gap}$", fontsize=8)
    fig.suptitle("Regime taxonomy in closure-readout phase space", fontsize=13)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.94, bottom=0.05, hspace=0.55, wspace=0.28)
    fig.savefig(output_path, dpi=190, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_latent_split_diagnostic(output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tr = make_phase_trace("Q2_latent", seed=6, stride=6, smoothing=5)
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 3.4))
    axes[0].plot(tr.t, tr.x_a, lw=1.5, label="patch A", color=BLUE)
    axes[0].plot(tr.t, tr.x_b, lw=1.5, label="patch B", color=ORANGE)
    axes[0].plot(tr.t, tr.x_base, lw=1.5, label="base", color=GREEN)
    axes[0].set_title("Q2 latent split")
    axes[0].set_xlabel("time")
    axes[0].set_ylabel("state")
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=8, frameon=False)

    axes[1].plot(tr.t, tr.d_obs, lw=1.2, label=r"$D_{obs}$", color=ORANGE)
    axes[1].plot(tr.t, tr.k_gap, lw=1.7, label=r"$K_{gap}$", color=BLUE)
    axes[1].plot(tr.t, tr.p_manifest * TAU_D, lw=1.4, label=r"$P_D$ scaled", color=GREEN)
    axes[1].axhline(TAU_D, ls="--", lw=0.9, color=ORANGE)
    axes[1].axhline(TAU_K, ls=":", lw=0.9, color=BLUE)
    axes[1].set_title("Readout and closure gap")
    axes[1].set_xlabel("time")
    axes[1].set_ylabel("magnitude")
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=8, frameon=False)

    sc = axes[2].scatter(tr.d_obs, tr.k_gap, c=tr.t, s=16, cmap=TIME_CMAP)
    axes[2].axvline(TAU_D, ls="--", lw=0.9, color=ORANGE)
    axes[2].axhline(TAU_K, ls=":", lw=0.9, color=BLUE)
    axes[2].set_title("Phase map")
    axes[2].set_xlabel(r"$D_{obs}$")
    axes[2].set_ylabel(r"$K_{gap}$")
    axes[2].grid(alpha=0.25)
    fig.colorbar(sc, ax=axes[2], label="time")
    fig.subplots_adjust(left=0.06, right=0.98, top=0.88, bottom=0.16, wspace=0.30)
    fig.savefig(output_path, dpi=190, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_interface_phase_map(sweep: pd.DataFrame, output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    strides = sorted(sweep["stride"].unique())
    smoothings = sorted(sweep["smoothing"].unique())
    manifest = sweep.groupby(["smoothing", "stride"])["manifest"].mean().unstack("stride").reindex(index=smoothings, columns=strides)

    def entropy(labels: pd.Series) -> float:
        p = labels.value_counts(normalize=True)
        if len(p) <= 1:
            return 0.0
        return float(-(p * np.log(p)).sum() / np.log(max(2, p.shape[0])))

    ent = sweep.groupby(["smoothing", "stride"])["phase_label"].apply(entropy).unstack("stride").reindex(index=smoothings, columns=strides)
    kmax = sweep.groupby(["smoothing", "stride"])["K_gap_max"].mean().unstack("stride").reindex(index=smoothings, columns=strides)

    fig = plt.figure(figsize=(12.5, 7.3))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.55, 1.0], height_ratios=[1.0, 1.0], wspace=0.30, hspace=0.40)
    ax0 = fig.add_subplot(gs[:, 0])
    im0 = ax0.imshow(manifest.to_numpy(), origin="lower", aspect="auto", vmin=0, vmax=1, cmap=MANIFEST_CMAP)
    ax0.set_xticks(np.arange(len(strides)))
    ax0.set_yticks(np.arange(len(smoothings)))
    ax0.set_xticklabels(strides)
    ax0.set_yticklabels(smoothings)
    ax0.set_xlabel("observation stride")
    ax0.set_ylabel("observation smoothing")
    ax0.set_title("Manifest probability in interface space")
    ax0.grid(False)
    # Keep the heatmap uncluttered: the left panel encodes manifest probability,
    # while the right panels show boundary uncertainty and closure support.
    cb0 = fig.colorbar(im0, ax=ax0)
    cb0.set_label(r"Pr(manifest)")

    ax1 = fig.add_subplot(gs[0, 1])
    vmax_ent = max(0.10, float(ent.to_numpy().max()))
    im1 = ax1.imshow(ent.to_numpy(), origin="lower", aspect="auto", vmin=0, vmax=vmax_ent, cmap=ENTROPY_CMAP)
    ax1.set_xticks(np.arange(len(strides)))
    ax1.set_yticks(np.arange(len(smoothings)))
    ax1.set_xticklabels(strides)
    ax1.set_yticklabels(smoothings)
    ax1.set_xlabel("observation stride")
    ax1.set_ylabel("observation smoothing")
    ax1.set_title("Boundary uncertainty")
    cb1 = fig.colorbar(im1, ax=ax1)
    cb1.set_label("normalized entropy")

    ax2 = fig.add_subplot(gs[1, 1])
    k_by_stride = sweep.groupby("stride")["K_gap_max"].agg(["mean", "min", "max"]).reindex(index=strides)
    ax2.plot(strides, k_by_stride["mean"].to_numpy(dtype=float), marker="o", lw=1.8, label="mean closure")
    ax2.fill_between(
        strides,
        k_by_stride["min"].to_numpy(dtype=float),
        k_by_stride["max"].to_numpy(dtype=float),
        alpha=0.18,
        label="range across interfaces",
    )
    ax2.axhline(TAU_K, ls="--", lw=1.0)
    ax2.set_title("Deep closure remains split")
    ax2.set_xlabel("observation stride")
    ax2.set_ylabel(r"$K_{gap}$ max")
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=7, frameon=False, loc="best")
    fig.subplots_adjust(left=0.06, right=0.98, top=0.88, bottom=0.16, wspace=0.30)
    fig.savefig(output_path, dpi=190, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_observer_phase_outcomes(summary: pd.DataFrame, output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    phase_order = ["same-rejected", "phantom", "latent-hidden", "misread-partial", "manifest-readable"]
    phase_colors = {
        "same-rejected": GRAY,
        "phantom": ORANGE,
        "latent-hidden": BLUE,
        "misread-partial": BROWN,
        "manifest-readable": GREEN,
    }
    observers = [
        "single_manifest_low",
        "single_manifest_high",
        "tension_observer",
        "audit_low",
        "audit_high",
        "full_ecology",
    ]
    pivot = summary.pivot_table(index="observer", columns="phase_outcome", values="fraction", fill_value=0.0).reindex(index=observers, columns=phase_order, fill_value=0.0)
    fig, ax = plt.subplots(figsize=(10.7, 5.4))
    bottom = np.zeros(len(pivot))
    for phase in phase_order:
        vals = pivot[phase].to_numpy()
        ax.bar(np.arange(len(pivot)), vals, bottom=bottom, label=phase, color=phase_colors[phase])
        bottom += vals
    ax.set_xticks(np.arange(len(pivot)))
    ax.set_xticklabels(pivot.index.tolist(), rotation=25, ha="right")
    ax.set_ylabel("fraction of blind challenges")
    ax.set_ylim(0, 1.02)
    ax.set_title("Blind protocol outcomes as phase labels")
    ax.legend(ncol=5, fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.30))
    ax.grid(axis="y", alpha=0.25)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.33)
    fig.savefig(output_path, dpi=190, bbox_inches="tight")
    plt.close(fig)
    return output_path
