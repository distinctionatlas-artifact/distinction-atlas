"""Observer models for DistinctionAtlas.

Observers differ by feature access, query coverage, and resource budget.  They
all use the same deterministic recognition primitive so that benchmark effects
come from the observer ecology, not from arbitrary model tuning.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd

from .metrics import adjusted_rand_index, bounded_score, cluster_separation


FEATURE_POOLS: Dict[str, List[str]] = {
    "manifest": ["x", "y"],
    "audit": ["x", "y", "z"],
    "tension": ["x", "y", "tension"],
    "full": ["x", "y", "z", "tension"],
}


@dataclass(frozen=True)
class ObserverConfig:
    name: str
    feature_policy: str = "manifest"
    query_coverage: float = 1.0
    resource_budget: float = 1.0
    detection_threshold: float = 5.00
    min_cluster_fraction: float = 0.12
    seed: int = 0

    def validate(self) -> None:
        if self.feature_policy not in FEATURE_POOLS:
            raise ValueError(f"Unknown feature_policy '{self.feature_policy}'. Known: {list(FEATURE_POOLS)}")
        if not 0.0 < self.query_coverage <= 1.0:
            raise ValueError("query_coverage must be in (0, 1]")
        if not 0.0 < self.resource_budget <= 1.0:
            raise ValueError("resource_budget must be in (0, 1]")

    @property
    def features(self) -> List[str]:
        pool = FEATURE_POOLS[self.feature_policy]
        k = max(1, int(np.ceil(len(pool) * self.resource_budget)))
        return pool[:k]


def default_observers() -> List[ObserverConfig]:
    return [
        ObserverConfig(
            name="single_manifest_low",
            feature_policy="manifest",
            query_coverage=0.35,
            resource_budget=0.50,
            detection_threshold=2.15,
        ),
        ObserverConfig(
            name="single_manifest_high",
            feature_policy="manifest",
            query_coverage=0.85,
            resource_budget=1.00,
        ),
        ObserverConfig(
            name="audit_low",
            feature_policy="audit",
            query_coverage=0.45,
            resource_budget=0.67,
            detection_threshold=5.00,
        ),
        ObserverConfig(
            name="audit_high",
            feature_policy="audit",
            query_coverage=0.85,
            resource_budget=1.00,
            detection_threshold=5.00,
        ),
        ObserverConfig(
            name="tension_observer",
            feature_policy="tension",
            query_coverage=0.85,
            resource_budget=1.00,
        ),
        ObserverConfig(
            name="full_ecology",
            feature_policy="full",
            query_coverage=1.00,
            resource_budget=0.75,
            detection_threshold=5.00,
        ),
    ]


def _standardize(X: np.ndarray) -> np.ndarray:
    mu = X.mean(axis=0, keepdims=True)
    sigma = X.std(axis=0, keepdims=True)
    sigma[sigma < 1e-8] = 1.0
    return (X - mu) / sigma


def _first_pc_projection(X: np.ndarray) -> np.ndarray:
    Xc = X - X.mean(axis=0, keepdims=True)
    # Most benchmark recognition calls test one accessible channel at a time.
    # Avoid unnecessary SVDs so reviewer scripts stay fast in CPU-only containers.
    if Xc.ndim == 2 and Xc.shape[1] == 1:
        return Xc[:, 0]
    try:
        cov = (Xc.T @ Xc) / max(Xc.shape[0] - 1, 1)
        vals, vecs = np.linalg.eigh(cov)
        direction = vecs[:, int(np.argmax(vals))]
    except np.linalg.LinAlgError:
        direction = np.zeros(X.shape[1])
        direction[0] = 1.0
    return Xc @ direction


def _deterministic_two_means(X: np.ndarray, max_iter: int = 30) -> np.ndarray:
    """A tiny deterministic two-cluster recognizer.

    Initialization uses the first principal component; this avoids random
    variation inside the observer and keeps seeds devoted to data generation and
    query sampling.
    """
    if X.shape[0] < 4:
        return np.zeros(X.shape[0], dtype=int)
    proj = _first_pc_projection(X)
    q25, q75 = np.percentile(proj, [25, 75])
    centers = np.vstack([X[proj <= q25].mean(axis=0), X[proj >= q75].mean(axis=0)])
    if not np.all(np.isfinite(centers)):
        centers = np.vstack([X[np.argmin(proj)], X[np.argmax(proj)]])
    labels = np.zeros(X.shape[0], dtype=int)
    for _ in range(max_iter):
        d0 = np.linalg.norm(X - centers[0], axis=1)
        d1 = np.linalg.norm(X - centers[1], axis=1)
        new_labels = (d1 < d0).astype(int)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for k in (0, 1):
            if np.any(labels == k):
                centers[k] = X[labels == k].mean(axis=0)
    return labels




def _best_axis_two_means(X: np.ndarray) -> Tuple[np.ndarray, float, int]:
    """Choose the most separable one-dimensional projection among accessible features.

    This models a simple compression-limited observer: it can inspect all
    accessible channels, but it commits to the single projection that gives the
    most stable candidate distinction.  The benchmark then asks whether that
    distinction matches the hidden generator labels.
    """
    best_labels = np.zeros(X.shape[0], dtype=int)
    best_sep = -1.0
    best_dim = 0
    for j in range(X.shape[1]):
        xj = X[:, [j]]
        labels = _deterministic_two_means(xj)
        sep = cluster_separation(xj, labels)
        if sep > best_sep:
            best_labels = labels
            best_sep = sep
            best_dim = j
    return best_labels, float(best_sep), int(best_dim)

def observe_trajectory(df: pd.DataFrame, observer: ObserverConfig) -> Dict[str, float | int | str]:
    """Evaluate one observer on one trajectory."""
    observer.validate()
    rng = np.random.default_rng(observer.seed + int(df["seed"].iloc[0]) * 1009)

    # Query-limited observer. Ensure post-split points are not accidentally
    # removed entirely unless coverage is truly tiny.
    n = len(df)
    k = max(8, int(round(n * observer.query_coverage)))
    idx = np.sort(rng.choice(np.arange(n), size=min(k, n), replace=False))
    qdf = df.iloc[idx].copy()

    features = observer.features

    # The recognition protocol is blind to the latent labels but is evaluated in
    # the post-commitment window.  This mirrors benchmark settings where the
    # generator defines a candidate regime window but the observer must recover
    # the distinction without seeing the ground truth labels.
    eval_mask = qdf["split_active"].astype(bool).to_numpy()
    if int(eval_mask.sum()) < 4:
        eval_mask = np.ones(len(qdf), dtype=bool)

    q_eval = qdf.loc[eval_mask]
    X_eval = _standardize(q_eval[features].to_numpy(dtype=float))
    pred_eval, sep, selected_dim = _best_axis_two_means(X_eval)
    selected_feature = features[selected_dim]
    counts = np.bincount(pred_eval, minlength=2) / max(len(pred_eval), 1)
    balanced = bool(np.min(counts) >= observer.min_cluster_fraction)
    split_detected = bool((sep >= observer.detection_threshold) and balanced)

    true_eval = q_eval["true_regime"].to_numpy(dtype=int)
    true_has_split = bool(np.unique(df.loc[df["split_active"] == 1, "true_regime"]).shape[0] > 1)

    if true_has_split and true_eval.shape[0] >= 4:
        ari = adjusted_rand_index(true_eval, pred_eval)
        ari_score = bounded_score(ari)
        readability = ari_score if split_detected else 0.0
    elif not true_has_split:
        ari = 0.0
        ari_score = 0.0
        readability = 1.0 if not split_detected else 0.0
    else:
        ari = 0.0
        ari_score = 0.0
        readability = 0.0

    false_worldhood = int((not true_has_split) and split_detected)
    hidden_collapse = int(true_has_split and not split_detected)
    misaligned_split = int(true_has_split and split_detected and ari_score < 0.50)
    misread_regime = int(false_worldhood or hidden_collapse or misaligned_split)
    if false_worldhood:
        error_type = "false_worldhood"
    elif hidden_collapse:
        error_type = "hidden_collapse"
    elif misaligned_split:
        error_type = "misaligned_split"
    else:
        error_type = "none"

    return {
        "run_id": str(df["run_id"].iloc[0]),
        "mechanism": str(df["mechanism"].iloc[0]),
        "data_seed": int(df["seed"].iloc[0]),
        "observer": observer.name,
        "feature_policy": observer.feature_policy,
        "features": "+".join(features),
        "selected_feature": selected_feature,
        "query_coverage": float(observer.query_coverage),
        "resource_budget": float(observer.resource_budget),
        "separation": float(sep),
        "split_detected": int(split_detected),
        "true_has_split": int(true_has_split),
        "ari": float(ari),
        "readability": float(readability),
        "false_worldhood": false_worldhood,
        "hidden_collapse": hidden_collapse,
        "misaligned_split": misaligned_split,
        "misread_regime": misread_regime,
        "error_type": error_type,
        "n_queried": int(len(qdf)),
    }
