#!/usr/bin/env python3
"""Replace reviewer URL placeholders in Croissant metadata.

Usage:
  python scripts/set_review_urls.py --repo-url https://github.com/<anon>/distinction-atlas
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CROISSANT = REPO / "data" / "metadata" / "croissant.json"
CITATION = REPO / "CITATION.cff"
CSV_REL = "data/generated/distinction_atlas_synthetic_v0_3.csv"


def clean_url(url: str) -> str:
    url = url.strip().rstrip("/")
    if not (url.startswith("https://") or url.startswith("http://")):
        raise ValueError("URL must start with http:// or https://")
    return url


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-url", required=True, help="Anonymous reviewer-accessible repository URL")
    parser.add_argument("--dataset-url", default=None, help="Dataset landing page URL; defaults to <repo>/tree/main/data")
    parser.add_argument("--csv-url", default=None, help="Direct CSV URL; defaults to <repo>/raw/main/<csv>")
    args = parser.parse_args()

    repo_url = clean_url(args.repo_url)
    dataset_url = clean_url(args.dataset_url) if args.dataset_url else f"{repo_url}/tree/main/data"
    csv_url = clean_url(args.csv_url) if args.csv_url else f"{repo_url}/raw/main/{CSV_REL}"

    metadata = json.loads(CROISSANT.read_text(encoding="utf-8"))
    metadata["url"] = dataset_url
    if not metadata.get("distribution"):
        raise ValueError("Croissant metadata has no distribution field")
    metadata["distribution"][0]["contentUrl"] = csv_url
    CROISSANT.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

    updated = [str(CROISSANT.relative_to(REPO))]
    if CITATION.exists():
        citation = CITATION.read_text(encoding="utf-8")
        citation = citation.replace("https://example.org/distinction-atlas-v0-4-2-reviewer-url-placeholder", repo_url)
        citation = citation.replace("https://example.org/distinction-atlas-v0-4-reviewer-url-placeholder", repo_url)
        citation = citation.replace("https://example.org/distinction-atlas-v0-4-1-reviewer-url-placeholder", repo_url)
        CITATION.write_text(citation, encoding="utf-8")
        updated.append(str(CITATION.relative_to(REPO)))

    print(json.dumps({"updated": updated, "dataset_url": dataset_url, "csv_url": csv_url, "repo_url": repo_url}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
