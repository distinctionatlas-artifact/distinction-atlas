# Anonymization plan for review

## Repository

Use an anonymous review repository or anonymous Git bridge. Remove personal account names from commit history if the review mode requires double-blind anonymity.

## Data hosting

Host the generated CSV snapshot under an anonymous project or organization page when possible. Replace placeholder URLs in `data/metadata/croissant.json` with the final review-accessible hosted dataset URL.

## Manuscript

Use the E&D NeurIPS style option in the paper skeleton and avoid author-identifying text. Project names such as `DistinctionAtlas` are acceptable, but avoid lab names, personal websites, or institution-specific hosting unless single-blind review is explicitly chosen for a defensible reason.

## Metadata

Check that the Croissant file does not leak author names, personal URLs, institutional paths, or local file paths before submission.
