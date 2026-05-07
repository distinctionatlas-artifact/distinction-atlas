# DistinctionAtlas v0.4.4 final submission steps

## 1. Run local validation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -u scripts/run_all.py
pytest -q
```

## 2. Create anonymous repository

Use an account whose profile does not contain real name, institution, personal email, homepage, or identifiable avatar.

```bash
git init
git config user.name "DistinctionAtlas Authors"
git config user.email "<YOUR_GITHUB_NOREPLY_EMAIL>"
git add .
git commit -m "Initial anonymous v0.4.4 submission artifact"
git branch -M main
git remote add origin <ANONYMOUS_REPO_URL>
git push -u origin main
```

## 3. Replace metadata URLs

```bash
python scripts/set_review_urls.py --repo-url <ANONYMOUS_REPO_URL>
git add data/metadata/croissant.json
git commit -m "Update anonymous review URLs in Croissant metadata"
git push
```

## 4. Check submission readiness

```bash
python scripts/check_submission_ready.py
```

Optional identity scan:

```bash
python scripts/check_submission_ready.py --term "<your name>" --term "<your institution>" --term "<your private email>"
```

## 5. Incognito reviewer test

Open the repository in a logged-out or incognito browser. Confirm that a reviewer can see the README, download the repository, and run the quickstart without requesting access.

## 6. OpenReview uploads

Upload:

- `paper/main.pdf`
- final anonymous repository URL as Code URL
- `distinction-atlas-v0.4.4.zip` as supplementary material if the form allows
- `data/metadata/croissant.json` if the form asks for Croissant metadata

Use `paper/openreview_fields_v0_4_4.md` for copy-paste fields.
