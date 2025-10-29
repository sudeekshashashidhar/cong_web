# Session Context
- Working directory: `congweb`.
- Key scripts: `main.py` generates per-city job pages; `home.py` builds the site landing page; city templates live under `templates/index.html`.
- Existing city pages already include a client-side filter that reads the `q` query parameter and hides cards whose text does not include every search term.

# Pending Work
- After next data refresh, spot-check a few city pages in the browser to confirm the anchored job-link spacing still looks good with longer descriptions.

# Constraints & Tooling
- Use `uv` for any Python execution or dependency changes.
- Follow the concise, comment-light coding style from `AGENTS.md`.
- Remember to keep updates minimal while meeting the filtering requirement.

# Latest Changes
- Added keyword input and submit handling in `home.py` so the generated landing page now appends `?q=` when a skill or role is supplied.
- Introduced a wide-screen grid tweak in the same template to keep the three form controls aligned.
- Documented the end-to-end keyword flow in `docs/keyword-filtering.md`.
- Refactored `main.py` to reuse a single `requests.Session`, cache template markup, and expose pacing/output knobs through CLI flags.
- Added `docs/generation-config.md` to outline the new runtime configuration options.
- Locked the “Job Posting” button to each card’s bottom edge by giving `.card-actions` an absolute position with reserved padding; updated `templates/index.html`, `style.css`, `main.py`’s fallback CSS, and every existing `dist/*/index.html` & `style.css` so generated snapshots stay consistent.
- Raised the default Adzuna crawl depth to 8 pages per city. `--max-pages` now defaults to 8 (pass 0 for unlimited), and docs were refreshed so future runs automatically pull a deeper slice of listings.
- Replaced the generic “Job Titles Snapshot” header in every generated city page under `dist/*/index.html` with the formatted city name and a subtitle of the form `Fetched jobs from "City, NC"`.

# Repo State Notes
- Local branch `main` currently has no commits; `git status` reports “No commits yet” with a very large staged set (mix of generated assets, docs, `main.py`, etc.) plus additional unstaged edits and a few untracked files.
- Because there is no initial commit, pushing to GitHub with `git push -u origin main` fails with `src refspec main does not match any`.
