"""Artifact diagnostics and qualitative benchmark checks.

These checks are not a substitute for statistical evaluation. They are intended
as reviewer-facing invariants: the released benchmark should keep the core
qualitative regimes stable across refactors.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List

import pandas as pd


@dataclass(frozen=True)
class DiagnosticCheck:
    name: str
    description: str
    passed: bool
    value: float
    threshold: float
    comparator: str

    def as_dict(self) -> Dict[str, float | str | bool]:
        return {
            "name": self.name,
            "description": self.description,
            "passed": self.passed,
            "value": float(self.value),
            "threshold": float(self.threshold),
            "comparator": self.comparator,
        }


def _metric(summary: pd.DataFrame, mechanism: str, observer: str, metric: str) -> float:
    row = summary[(summary["mechanism"] == mechanism) & (summary["observer"] == observer)]
    if row.empty:
        raise KeyError(f"Missing summary row for mechanism={mechanism!r}, observer={observer!r}")
    return float(row.iloc[0][metric])


def qualitative_checks(summary: pd.DataFrame) -> List[DiagnosticCheck]:
    """Return core qualitative checks for the MVP suite.

    The constants are deliberately broad. They check that the artifact still
    expresses the intended phenomena, not that a specific numeric table is
    frozen forever.
    """
    checks: List[DiagnosticCheck] = []

    def ge(name: str, desc: str, value: float, threshold: float) -> None:
        checks.append(DiagnosticCheck(name, desc, value >= threshold, value, threshold, ">="))

    def le(name: str, desc: str, value: float, threshold: float) -> None:
        checks.append(DiagnosticCheck(name, desc, value <= threshold, value, threshold, "<="))

    ge(
        "manifest_visible_to_manifest_observer",
        "Manifest splits should be readable by a high-coverage manifest observer.",
        _metric(summary, "manifest_split", "single_manifest_high", "readability_mean"),
        0.85,
    )
    le(
        "hidden_collapses_for_manifest_observer",
        "Hidden splits should not be readable through manifest-only access.",
        _metric(summary, "hidden_split", "single_manifest_high", "readability_mean"),
        0.20,
    )
    ge(
        "hidden_rescued_by_audit_observer",
        "Audit access should rescue hidden splits.",
        _metric(summary, "hidden_split", "audit_high", "readability_mean"),
        0.85,
    )
    ge(
        "null_can_trigger_false_regime_readout_under_brittle_projection",
        "A brittle low-resource observer should hallucinate splits on the null control.",
        _metric(summary, "null_stationary", "single_manifest_low", "false_worldhood_rate"),
        0.50,
    )
    le(
        "null_safe_under_full_ecology",
        "The full ecology should avoid false regime readout on the null control.",
        _metric(summary, "null_stationary", "full_ecology", "false_worldhood_rate"),
        0.10,
    )
    ge(
        "compression_trap_rescued_by_audit",
        "Audit access should make the compression-trap mechanism readable.",
        _metric(summary, "compression_trap", "audit_high", "readability_mean"),
        0.85,
    )
    le(
        "compression_trap_degrades_manifest_high",
        "A high-coverage manifest-only observer should still struggle with compression traps.",
        _metric(summary, "compression_trap", "single_manifest_high", "readability_mean"),
        0.35,
    )
    return checks


def checks_to_frame(checks: Iterable[DiagnosticCheck]) -> pd.DataFrame:
    return pd.DataFrame([c.as_dict() for c in checks])


def all_passed(checks: Iterable[DiagnosticCheck]) -> bool:
    return all(c.passed for c in checks)
