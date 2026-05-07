# Final OpenReview upload steps for DistinctionAtlas v0.4.4

1. Push this repository to an anonymous public GitHub/GitLab repository.

2. Replace reviewer URL placeholders:

```bash
python scripts/set_review_urls.py --repo-url <ANONYMOUS_REPO_URL>
```

3. Verify no active placeholders remain in metadata:

```bash
grep -R "example.org\|reviewer-url-placeholder" -n data/metadata/croissant.json CITATION.cff
```

4. Run the lightweight submission check:

```bash
python scripts/check_submission_ready.py
```

5. From a clean clone, run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -u scripts/run_phase_grammar.py
python -u scripts/run_smoke_test.py
python -u scripts/run_blind_protocol.py
python -u scripts/validate_artifact.py
```

6. Upload to OpenReview:

- PDF: `paper/main.pdf`
- Code URL: `<ANONYMOUS_REPO_URL>`
- Supplementary material: final zipped repo
- Dataset URL: leave blank if allowed; if required, use `<ANONYMOUS_REPO_URL>/tree/main/data` and note that the CSV is supporting material.
