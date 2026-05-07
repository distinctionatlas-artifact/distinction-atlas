#!/usr/bin/env python3
"""Local checks before uploading DistinctionAtlas to OpenReview.

This checker does not replace the official Croissant validator.  It catches the
common local failures: missing PDF/abstract, unreplaced metadata placeholders,
missing reviewer outputs, stale run_all report, and optional identity terms.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "paper/main.pdf",
    "paper/openreview_abstract.txt",
    "README.md",
    "REVIEWER_GUIDE.md",
    "Dockerfile",
    "requirements.txt",
    "scripts/run_all.py",
    "scripts/run_phase_grammar.py",
    "scripts/run_smoke_test.py",
    "scripts/run_blind_protocol.py",
    "scripts/validate_artifact.py",
    "data/metadata/croissant.json",
    "data/generated/distinction_atlas_synthetic_v0_3.csv",
]

PLACEHOLDER_PATTERNS = ["example.org", "reviewer-url-placeholder", "placeholder"]

SCAN_SUFFIXES = {".md", ".txt", ".tex", ".json", ".py", ".toml", ".yml", ".yaml", ".cff"}
EXCLUDE_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", "outputs", "data/generated"}
EXCLUDE_FILES = {"paper/neurips_2026.sty"}


def rel(path: Path) -> str:
    return str(path.relative_to(REPO))


def scan_terms(terms: list[str]) -> list[dict[str, object]]:
    hits = []
    lowered = [(t, t.lower()) for t in terms if t.strip()]
    if not lowered:
        return hits
    for p in REPO.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in SCAN_SUFFIXES:
            continue
        rp = rel(p)
        if rp in EXCLUDE_FILES or any(part in EXCLUDE_PARTS for part in p.parts):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        low = text.lower()
        for raw, term in lowered:
            if term in low:
                line_no = next((i for i, line in enumerate(text.splitlines(), start=1) if term in line.lower()), None)
                hits.append({"file": rp, "term": raw, "line": line_no})
    return hits


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--term", action="append", default=[], help="Optional identity/sensitive term to scan for")
    args = parser.parse_args()

    problems = []
    for f in REQUIRED_FILES:
        if not (REPO / f).exists():
            problems.append(f"missing required file: {f}")

    croissant_path = REPO / "data" / "metadata" / "croissant.json"
    if croissant_path.exists():
        metadata_text = croissant_path.read_text(encoding="utf-8")
        metadata = json.loads(metadata_text)
        for pattern in PLACEHOLDER_PATTERNS:
            if pattern in metadata_text:
                problems.append(f"Croissant metadata still contains placeholder pattern: {pattern}")
        for key in ["url", "distribution", "recordSet"]:
            if key not in metadata:
                problems.append(f"Croissant metadata missing key: {key}")

    run_all_report = REPO / "outputs" / "run_all_report.json"
    if run_all_report.exists():
        report = json.loads(run_all_report.read_text(encoding="utf-8"))
        if report.get("status") != "passed":
            problems.append("outputs/run_all_report.json does not report status=passed")
    else:
        problems.append("missing outputs/run_all_report.json; run python -u scripts/run_all.py")

    term_hits = scan_terms(args.term)
    if term_hits:
        problems.append(f"identity/sensitive term hits found: {term_hits[:10]}")

    result = {
        "benchmark": "DistinctionAtlas",
        "version": "0.4.4",
        "status": "passed" if not problems else "failed",
        "problems": problems,
        "identity_terms_checked": args.term,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
