"""Metrics for interface-dependent regime readability."""

from __future__ import annotations

from itertools import combinations
from typing import Iterable

import numpy as np


def adjusted_rand_index(labels_true: Iterable[int], labels_pred: Iterable[int]) -> float:
    """Compute Adjusted Rand Index without an sklearn dependency.

    Returns 1 for perfect agreement, approximately 0 for chance agreement, and
    can be negative when agreement is worse than chance.
    """
    true = np.asarray(list(labels_true), dtype=int)
    pred = np.asarray(list(labels_pred), dtype=int)
    if true.shape[0] != pred.shape[0]:
        raise ValueError("labels_true and labels_pred must have the same length")
    n = true.shape[0]
    if n < 2:
        return 0.0

    true_vals, true_inv = np.unique(true, return_inverse=True)
    pred_vals, pred_inv = np.unique(pred, return_inverse=True)
    contingency = np.zeros((len(true_vals), len(pred_vals)), dtype=np.int64)
    for i, j in zip(true_inv, pred_inv):
        contingency[i, j] += 1

    def comb2(x: np.ndarray) -> float:
        return float(np.sum(x * (x - 1) / 2.0))

    sum_comb_c = comb2(contingency)
    sum_comb_true = comb2(contingency.sum(axis=1))
    sum_comb_pred = comb2(contingency.sum(axis=0))
    total_pairs = n * (n - 1) / 2.0
    if total_pairs == 0:
        return 0.0
    expected = (sum_comb_true * sum_comb_pred) / total_pairs
    max_index = 0.5 * (sum_comb_true + sum_comb_pred)
    denom = max_index - expected
    if abs(denom) < 1e-12:
        return 1.0 if sum_comb_c == max_index else 0.0
    return float((sum_comb_c - expected) / denom)


def bounded_score(x: float) -> float:
    """Map ARI-like values into [0, 1] for human-readable reports."""
    return float(max(0.0, min(1.0, x)))


def cluster_separation(X: np.ndarray, labels: np.ndarray) -> float:
    """Between/within separation for two clusters."""
    X = np.asarray(X, dtype=float)
    labels = np.asarray(labels, dtype=int)
    unique = np.unique(labels)
    if len(unique) < 2:
        return 0.0
    centers = []
    within = []
    for lab in unique:
        pts = X[labels == lab]
        if pts.shape[0] == 0:
            continue
        c = pts.mean(axis=0)
        centers.append(c)
        within.append(np.mean(np.linalg.norm(pts - c, axis=1)))
    if len(centers) < 2:
        return 0.0
    between = max(np.linalg.norm(a - b) for a, b in combinations(centers, 2))
    return float(between / (np.mean(within) + 1e-8))
