# Official NeurIPS E&D alignment notes

DistinctionAtlas should be positioned as an **executable evaluation artifact**: a benchmark suite, data generator, observer protocol, and reproducibility package.

## Track fit

The paper should emphasize that the contribution is an evaluation protocol / benchmark / tool that advances how evaluative claims are constructed and interpreted. It does not need to introduce a new model or outperform a prior method.

## Code requirement

Because the primary contribution is a reusable executable artifact, the code must be available to reviewers at submission time, executable, documented, and anonymized as far as possible for double-blind review.

## Dataset hosting posture

The static CSV snapshot is supporting material. If the submission is framed primarily as an executable environment/codebase, dedicated dataset hosting is not required by the hosting guideline. If the snapshot is presented as a dataset contribution, then provide a reviewer-accessible dataset URL and upload a validated Croissant metadata file with core and minimal RAI fields.

## Current package state

- `paper/main.tex` uses the official `neurips_2026.sty` with the `eandd` option.
- `paper/main.pdf` compiles from the included LaTeX source.
- `paper/checklist_distinctionatlas.tex` is filled and included after references.
- `data/metadata/croissant.json` includes core fields plus minimal RAI/provenance fields for the synthetic snapshot.
- `scripts/validate_artifact.py` checks the local Croissant starter fields and benchmark qualitative invariants.
- `scripts/run_all.py` passed locally.

## Remaining external actions

- Replace placeholder URLs with anonymous reviewer-accessible repository and, only if needed, dataset-hosting URLs.
- Run the official online Croissant validator on the final hosted metadata/dataset pair.
- Re-clone the anonymous artifact and run `python -u scripts/run_all.py` before full paper submission.
