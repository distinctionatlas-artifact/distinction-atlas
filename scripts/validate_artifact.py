#!/usr/bin/env python3
"""Validate the DistinctionAtlas executable artifact.

This script is intentionally lightweight and reviewer-facing. It checks that
configs parse, core scripts can generate results, the main qualitative benchmark
invariants hold, and the Croissant starter JSON is syntactically valid.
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


from distinction_atlas.diagnostics import all_passed, checks_to_frame, qualitative_checks
from distinction_atlas.experiments import run_grid, summarize_results
from distinction_atlas.generators import MECHANISMS
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.plotting import plot_error_modes, plot_readability_phase
from distinction_atlas.phase_grammar import make_regime_table


def _load_json(path: Path) -> None:
    with path.open("r", encoding="utf-8") as f:
        json.load(f)


def check_croissant_metadata(path: Path) -> dict[str, object]:
    with path.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    required = {
        "@context", "@type", "name", "url", "license", "distribution", "recordSet",
        "rai:dataUseCases", "rai:dataLimitations", "rai:dataBiases",
        "rai:personalSensitiveInformation", "rai:hasSyntheticData",
        "prov:wasDerivedFrom", "prov:wasGeneratedBy",
    }
    missing = sorted(required - set(meta.keys()))
    if missing:
        raise RuntimeError(f"Croissant metadata missing required starter fields: {missing}")
    if "conformsTo" not in meta and "dct:conformsTo" not in meta:
        raise RuntimeError("Croissant metadata must include conformsTo or dct:conformsTo.")
    if meta.get("rai:hasSyntheticData") is not True:
        raise RuntimeError("DistinctionAtlas snapshot should declare rai:hasSyntheticData=true.")
    distributions = meta.get("distribution", [])
    if not distributions:
        raise RuntimeError("Croissant metadata distribution must not be empty.")
    content_urls = [d.get("contentUrl") for d in distributions if isinstance(d, dict)]
    for content_url in content_urls:
        if content_url and not (path.parent / content_url).resolve().exists():
            raise RuntimeError(f"Croissant contentUrl does not resolve locally: {content_url}")
    return {
        "path": rel(path),
        "required_fields_present": sorted(required),
        "distribution_count": len(distributions),
        "record_set_count": len(meta.get("recordSet", [])),
        "has_synthetic_data": bool(meta.get("rai:hasSyntheticData")),
    }


def main() -> int:
    out_dir = REPO / "outputs" / "validation"
    out_dir.mkdir(parents=True, exist_ok=True)

    json_paths = sorted((REPO / "configs").glob("**/*.json")) + [REPO / "data" / "metadata" / "croissant.json"]
    for path in json_paths:
        _load_json(path)
    croissant_check = check_croissant_metadata(REPO / "data" / "metadata" / "croissant.json")

    print("running validation grid", flush=True)
    results = run_grid(mechanisms=MECHANISMS, seeds=range(8))
    print(f"validation grid complete: {results.shape[0]} rows", flush=True)
    required = {
        "mechanism",
        "observer",
        "readability",
        "false_worldhood",
        "hidden_collapse",
        "misread_regime",
        "error_type",
        "query_coverage",
        "resource_budget",
    }
    missing = sorted(required - set(results.columns))
    if missing:
        raise RuntimeError(f"Missing required result columns: {missing}")
    if not results["readability"].between(0, 1).all():
        raise RuntimeError("Readability scores must be in [0, 1].")

    summary = summarize_results(results)
    checks = qualitative_checks(summary)
    checks_df = checks_to_frame(checks)

    write_csv(out_dir / "validation_results.csv", results)
    write_csv(out_dir / "validation_summary.csv", summary)
    write_csv(out_dir / "qualitative_checks.csv", checks_df)
    print("rendering validation figures", flush=True)
    plot_readability_phase(results, out_dir / "validation_readability_phase.png")
    plot_error_modes(results, out_dir / "validation_error_modes.png")
    print("validation figures complete", flush=True)

    phase_table = make_regime_table(seeds=range(3))
    expected_phase = {
        "Q0_same": "same-regime",
        "Q1_surface_only": "surface-only",
        "Q2_latent": "latent-split",
        "Q3_manifest": "manifest-split",
    }
    phase_checks = []
    for scenario, label in expected_phase.items():
        vals = set(phase_table.loc[phase_table["scenario"] == scenario, "phase_label"].astype(str))
        phase_checks.append({"scenario": scenario, "expected": label, "observed": sorted(vals), "passed": label in vals})
    phase_checks_passed = all(c["passed"] for c in phase_checks)

    report = {
        "benchmark": "DistinctionAtlas",
        "version": "0.4.4",
        "mode": "artifact_validation",
        "n_results": int(results.shape[0]),
        "n_json_files_checked": len(json_paths),
        "croissant_metadata": croissant_check,
        "checks_passed": bool(all_passed(checks)) and bool(phase_checks_passed),
        "checks": [c.as_dict() for c in checks],
        "phase_grammar_checks_passed": bool(phase_checks_passed),
        "phase_grammar_checks": phase_checks,
        "outputs": {
            "results_csv": rel(out_dir / "validation_results.csv"),
            "summary_csv": rel(out_dir / "validation_summary.csv"),
            "qualitative_checks_csv": rel(out_dir / "qualitative_checks.csv"),
            "readability_figure": rel(out_dir / "validation_readability_phase.png"),
            "error_figure": rel(out_dir / "validation_error_modes.png"),
        },
    }
    write_json(out_dir / "validation_report.json", report)
    print(json.dumps(report, indent=2))
    return 0 if (all_passed(checks) and phase_checks_passed) else 2


if __name__ == "__main__":
    raise SystemExit(main())
