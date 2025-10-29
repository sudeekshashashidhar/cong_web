#!/usr/bin/env python3
import argparse
import os
import re
import time
import html
from pathlib import Path
from shutil import copy2
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional

import requests
import pandas as pd

# =========================
# Configuration
# =========================

APP_ID = os.getenv("ADZUNA_APP_ID", "dd160bca")
APP_KEY = os.getenv("ADZUNA_APP_KEY", "23481963b9c1fc0186c5c00caa9e13e9")

BASE_URL = "https://api.adzuna.com/v1/api/jobs/us/search/"
DISTANCE = 15              # miles radius for each city
RESULTS_PER_PAGE = 50      # Adzuna usually caps around 50
MAX_DAYS_OLD = 1           # only very recent jobs
SORT_BY = "date"
SLEEP_SECS = 5             # be kind to the API
REQUEST_TIMEOUT = 30       # seconds per request
MAX_PAGES = 8              # default number of API pages per city

# Project paths resolved relative to this file (robust even if run from elsewhere)
ROOT = Path(__file__).resolve().parent
OUT_DIR = (ROOT / "dist")
TEMPLATE_HTML = ROOT / "templates" / "index.html"  # MUST contain <!-- TITLES_HERE -->
CSS_SOURCE = ROOT / "style.css"
MARKER = "<!-- TITLES_HERE -->"

# Columns A–D to render (name in DataFrame -> CSS class in HTML)
FIELDS: List[Tuple[str, str]] = [
    ("Title",    "card-title"),
    ("Company",  "card-company"),
    ("Location", "card-location"),
    ("Category", "card-category"),
]


@dataclass(slots=True)
class GeneratorConfig:
    distance: int = DISTANCE
    results_per_page: int = RESULTS_PER_PAGE
    max_days_old: int = MAX_DAYS_OLD
    sort_by: str = SORT_BY
    sleep_seconds: float = SLEEP_SECS
    request_timeout: int = REQUEST_TIMEOUT
    max_pages: int | None = MAX_PAGES
    write_exports: bool = True
    copy_css: bool = True

# === 10+ example cities (ZIPs). Edit this list to suit your needs.
LOCATIONS: List[Dict[str, str]] = [
    {"label": "Charlotte, NC",      "where": "28277"},
    {"label": "Raleigh, NC",        "where": "27601"},
    {"label": "Durham, NC",         "where": "27701"},
    {"label": "Greensboro, NC",     "where": "27401"},
    {"label": "Winston-Salem, NC",  "where": "27101"},
    {"label": "Fayetteville, NC",   "where": "28301"},
    {"label": "Cary, NC",           "where": "27511"},
    {"label": "Wilmington, NC",     "where": "28401"},
    {"label": "Asheville, NC",      "where": "28801"},
    {"label": "Chapel Hill, NC",    "where": "27514"},
    {"label": "Greensville, NC",    "where": "27834"},
    {"label": "Gastonia, NC",       "where": "28052"},
    {"label": "Huntersville, NC",   "where": "28078"},
    {"label": "Kannapolis, NC",     "where": "28083"},
    {"label": "Mooresville, NC",    "where": "28115"},
    {"label": "Burlington, NC",     "where": "27215"},
    {"label": "Apex, NC",           "where": "27502"},
    {"label": "Jacksonville, NC",   "where": "28540"},
    {"label": "Wake Forest, NC",    "where": "27587"},
    {"label": "High Point, NC",     "where": "27260"},
]

# =========================
# Helpers
# =========================

def slugify(text: str) -> str:
    """Turn 'Charlotte, NC' -> 'charlotte-nc' for folder names."""
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "page"


def fetch_jobs(session: requests.Session, where: str, config: GeneratorConfig) -> List[Dict]:
    """Fetch jobs page-by-page from Adzuna for a 'where' (ZIP/city) and return list of rows."""
    all_jobs: List[Dict] = []
    page = 1
    print(f"🔎 Fetching jobs within {config.distance} miles of {where}...")

    while True:
        if config.max_pages and page > config.max_pages:
            print(f"⏹  Stopped at page limit ({config.max_pages}).")
            break
        url = f"{BASE_URL}{page}"
        params = {
            "app_id": APP_ID,
            "app_key": APP_KEY,
            "where": str(where),              # ZIP or city string
            "distance": config.distance,
            "results_per_page": config.results_per_page,
            "max_days_old": config.max_days_old,
            "sort_by": config.sort_by,
        }

        resp = session.get(url, params=params, timeout=config.request_timeout)
        if resp.status_code == 429:
            # Backoff if rate-limited
            print("⏳ Rate limited (429). Sleeping 10s...")
            time.sleep(10)
            continue
        if resp.status_code != 200:
            print(f"❌ Error {resp.status_code}: {resp.text}")
            break

        payload = resp.json()
        results = payload.get("results", [])
        if not results:
            print("✅ No more jobs found.")
            break

        for job in results:
            all_jobs.append({
                # A–D columns we render:
                "Title":    job.get("title", "No title"),
                "Company":  job.get("company", {}).get("display_name", "Unknown"),
                "Location": job.get("location", {}).get("display_name", "Unknown"),
                "Category": job.get("category", {}).get("label", ""),
                # extra fields stored in export (not displayed)
                "Created": job.get("created", ""),
                "Contract Time": job.get("contract_time", ""),
                "Salary Min": job.get("salary_min", ""),
                "Salary Max": job.get("salary_max", ""),
                "URL": job.get("redirect_url", ""),  # <-- Column E (used for hyperlink)
            })

        print(f"📄 Page {page}: {len(results)} jobs fetched")
        page += 1
        if config.sleep_seconds:
            time.sleep(config.sleep_seconds)

    return all_jobs


def normalize_df_for_fields(df: pd.DataFrame, field_names: List[str]) -> pd.DataFrame:
    """Ensure required columns exist (even if empty), preserving requested display order."""
    for name in field_names:
        if name not in df.columns:
            df[name] = ""
    return df[field_names + [c for c in df.columns if c not in field_names]]


def build_cards_for_fields(
    df: pd.DataFrame,
    fields: List[Tuple[str, str]],
    link_title_to_col: str = "URL",  # column whose value becomes the Job Posting button link
) -> str:
    """
    Generic card builder:
      fields: list of (column_name, css_class) in the order to show.
    If link_title_to_col is provided and present in df, a Job Posting button will link to it.
    Each box N corresponds to row N (row-aligned).
    """
    col_names = [name for name, _cls in fields]

    # Ensure required columns + the link column exist
    for name in col_names:
        if name not in df.columns:
            df[name] = ""
    if link_title_to_col and link_title_to_col not in df.columns:
        df[link_title_to_col] = ""

    # Prepare a working frame with the shown fields + the link column
    names = col_names + ([link_title_to_col] if link_title_to_col else [])
    df = (
        df[names]
        .fillna("")
        .astype(str)
        .applymap(str.strip)
    )

    url_idx = len(col_names) if link_title_to_col else None
    cards = []

    for idx, row in enumerate(df.itertuples(index=False, name=None), start=1):
        values = row[:len(col_names)]
        url = row[url_idx] if url_idx is not None else ""

        # Skip empty rows
        if all(val == "" for val in values):
            continue

        lines = []
        for (col_name, css_class), value in zip(fields, values):
            safe_text = html.escape(value) if value else "—"

            if col_name == "Title":
                lines.append(f'    <div class="{css_class}">{safe_text}</div>')
            else:
                lines.append(f'    <div class="{css_class}">{safe_text}</div>')

        if url:
            href = html.escape(url, quote=True)
            lines.append(
                '    <div class="card-actions">'
                f'<a class="card-link" href="{href}" target="_blank" rel="noopener noreferrer">Job Posting</a>'
                '</div>'
            )

        card_html = (
            f'  <div class="title-card" data-row="{idx}">\n'
            + "\n".join(lines) +
            "\n  </div>"
        )
        cards.append(card_html)

    cards_html = '<div class="title-grid">\n' + "\n".join(cards) + "\n</div>"

    # NEW: lightweight client-side filter that reads ?q=... and hides non-matching cards.
    filter_js = '''
<script>
(function(){
  try {
    const params = new URLSearchParams(window.location.search);
    const qraw = (params.get('q') || '').trim();
    if (!qraw) return;

    const q = qraw.toLowerCase();
    const terms = q.split(/\\s+/).filter(Boolean);
    const cards = document.querySelectorAll('.title-card');
    let shown = 0;

    cards.forEach(card => {
      const hay = card.textContent.toLowerCase();
      const match = terms.every(t => hay.includes(t));
      card.style.display = match ? '' : 'none';
      if (match) shown++;
    });

    // Small banner to show filter status and offer a "Clear" link
    const grid = document.querySelector('.title-grid');
    if (grid && grid.parentNode) {
      const bar = document.createElement('div');
      bar.setAttribute('role','status');
      bar.style.cssText = 'margin:12px 0 16px;padding:10px 12px;border:1px solid #e6e8eb;border-radius:12px;background:#fff;line-height:1.45;';
      // escape < > & in qraw
      const safe = qraw.replace(/[&<>]/g, s => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[s]));
      bar.innerHTML = 'Filtering by "<strong>' + safe + '</strong>" — <strong>' + shown + '</strong> match' + (shown===1?'':'es') + '. ' +
                      '<a href="' + location.pathname + '">Clear</a>';
      grid.parentNode.insertBefore(bar, grid);
    }
  } catch (e) {
    if (window.console) console.warn('Filter error:', e);
  }
})();
</script>
'''
    return cards_html + filter_js



def inject_into_template(
    template_markup: str,
    marker: str,
    insertion_html: str,
    source_path: Optional[Path] = None,
) -> str:
    """Return template markup with marker replaced by insertion_html."""
    if marker not in template_markup:
        origin = f" ({source_path})" if source_path else ""
        raise RuntimeError(
            f"Marker '{marker}' not found in template{origin}. "
            "Add it where you want the content to appear."
        )
    return template_markup.replace(marker, insertion_html)


def make_standalone_html(cards_html: str, page_title: str) -> str:
    """Fallback: build a self-contained page with inline CSS if template missing."""
    INLINE_CSS = """
:root { color-scheme: light; font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; --bg:#f6f7f9; --text:#111; --muted:#637183; --accent:#2463eb; --accent-dark:#1a44a6; }
* { box-sizing: border-box; } body { margin:0; background:var(--bg); color:var(--text); }
header { padding:16px 20px; font-weight:700; } main { padding:10px 20px 24px; }
.title-grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(320px,1fr)); gap:1.8rem; }
.title-card { background:linear-gradient(155deg, rgba(255,255,255,0.97), rgba(212,224,255,0.65)); border:1px solid rgba(36,99,235,0.18); border-radius:18px; padding:1.4rem 1.9rem 4.4rem; box-shadow:0 22px 45px rgba(15,31,62,0.14); line-height:1.5; position:relative; overflow:hidden; min-height:220px; display:flex; flex-direction:column; gap:0.75rem; }
.title-card::before { content:""; position:absolute; inset:0; background:radial-gradient(circle at top right, rgba(36,99,235,0.22), transparent 58%); opacity:0.85; }
.title-card > *:not(.card-actions) { position:relative; z-index:1; }
.card-title { font-weight:800; margin-bottom:6px; font-size:1.08rem; color:#10224a; }
.card-company { color:var(--muted); font-weight:600; margin-bottom:4px; }
.card-location { color:var(--accent); margin-bottom:8px; font-weight:600; }
.card-category { display:inline-block; margin-top:10px; padding:.32rem .72rem; border-radius:999px; background:rgba(36,99,235,.10); color:var(--accent); font-weight:700; font-size:.86rem; }
.card-actions { position:absolute; left:1.9rem; right:1.9rem; bottom:1.4rem; display:flex; justify-content:center; z-index:1; }
.card-link { display:inline-flex; align-items:center; justify-content:center; padding:0.55rem 1.2rem; border-radius:999px; background:var(--accent); color:#fff; text-decoration:none; font-weight:600; font-size:.9rem; box-shadow:0 10px 22px rgba(36,99,235,.25); transition:transform .2s ease, box-shadow .2s ease, background .2s ease; }
.card-link:hover { background:var(--accent-dark); transform:translateY(-1px); box-shadow:0 12px 28px rgba(36,99,235,.35); }
"""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{html.escape(page_title)}</title>
<style>{INLINE_CSS}</style>
</head>
<body>
<header>{html.escape(page_title)}</header>
<main>
{cards_html}
</main>
</body>
</html>"""


def generate_for_location(
    session: requests.Session,
    config: GeneratorConfig,
    template_markup: Optional[str],
    where: str,
    label: str,
) -> Dict[str, Path]:
    """
    Generate one city page under dist/<slug>/index.html, plus exports.
    Returns a dict of useful paths.
    """
    slug = slugify(label or where)
    city_out_dir = OUT_DIR / slug
    city_out_dir.mkdir(parents=True, exist_ok=True)

    # 1) Fetch ➜ DataFrame
    jobs = fetch_jobs(session, where, config)
    df = pd.DataFrame(jobs)

    paths = {
        "dir": city_out_dir,
        "injected_html": city_out_dir / "index.html",
        "standalone_html": city_out_dir / "standalone.html",
        "jobs_xlsx": city_out_dir / f"adzuna_jobs_{slug}.xlsx",
        "titles_xlsx": city_out_dir / f"unique_title_counts_{slug}.xlsx",
        "css": city_out_dir / "style.css",
        "label": label,
        "slug": slug,
    }

    if df.empty:
        print(f"⚠️ No jobs fetched for {label}. Writing empty standalone page.")
        empty_cards = '<div class="title-grid"><div class="title-card">No titles found for current filters.</div></div>'
        standalone_html = make_standalone_html(empty_cards, page_title=f"{label} Jobs (No Results)")
        paths["standalone_html"].write_text(standalone_html, encoding="utf-8")
        return paths

    # 2) Save exports
    if config.write_exports:
        df.to_excel(paths["jobs_xlsx"], index=False)
        title_counts = df["Title"].value_counts().reset_index()
        title_counts.columns = ["Title", "Job Count"]
        title_counts.to_excel(paths["titles_xlsx"], index=False)
        print(f"✅ {label}: saved {len(df)} jobs to '{paths['jobs_xlsx'].name}'")
    else:
        print(f"ℹ️ {label}: export writing disabled via configuration.")

    # 3) Ensure A–D exist & ordered
    df = normalize_df_for_fields(df, [name for name, _cls in FIELDS])

    # 4) Build cards (Title hyperlinked to URL / column E)
    cards_html = build_cards_for_fields(df, FIELDS, link_title_to_col="URL")

    # 5) Inject or fallback
    if template_markup:
        try:
            out_html = inject_into_template(template_markup, MARKER, cards_html, TEMPLATE_HTML)
            paths["injected_html"].write_text(out_html, encoding="utf-8")
            print(f"🌐 {label}: wrote injected HTML → {paths['injected_html']}")

            if config.copy_css:
                try:
                    if CSS_SOURCE.exists():
                        if not paths["css"].exists() or CSS_SOURCE.read_bytes() != paths["css"].read_bytes():
                            copy2(CSS_SOURCE, paths["css"])
                        print(f"🧩 {label}: CSS copied → {paths['css']}")
                    else:
                        print(f"ℹ️ {label}: 'style.css' not found; injected page will render unstyled.")
                except Exception as e:
                    print(f"⚠️ {label}: couldn't copy CSS: {e}")
            else:
                print(f"ℹ️ {label}: CSS copy skipped via configuration.")

        except RuntimeError as e:
            print(f"ℹ️ {label}: template injection not used ({e}). Writing standalone page instead.")
            standalone_html = make_standalone_html(cards_html, page_title=f"{label} — North Carolina Careers Hub")
            paths["standalone_html"].write_text(standalone_html, encoding="utf-8")
            print(f"🌐 {label}: wrote standalone HTML → {paths['standalone_html']}")
    else:
        print(f"ℹ️ {label}: template not available. Writing standalone page.")
        standalone_html = make_standalone_html(cards_html, page_title=f"{label} — North Carolina Careers Hub")
        paths["standalone_html"].write_text(standalone_html, encoding="utf-8")
        print(f"🌐 {label}: wrote standalone HTML → {paths['standalone_html']}")

    return paths


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    parser = argparse.ArgumentParser(
        description="Generate city job pages from the Adzuna API.",
    )
    parser.add_argument("--distance", type=int, default=DISTANCE, help="Search radius in miles.")
    parser.add_argument("--results-per-page", type=int, default=RESULTS_PER_PAGE, help="Results per API page.")
    parser.add_argument("--max-days-old", type=int, default=MAX_DAYS_OLD, help="Maximum age of listings in days.")
    parser.add_argument("--sort-by", default=SORT_BY, help="Adzuna sort key.")
    parser.add_argument("--sleep-seconds", type=float, default=SLEEP_SECS, help="Delay between API pages.")
    parser.add_argument("--request-timeout", type=int, default=REQUEST_TIMEOUT, help="Request timeout in seconds.")
    parser.add_argument(
        "--max-pages",
        type=int,
        default=MAX_PAGES,
        help=f"Limit the number of API pages per city (default {MAX_PAGES}; use 0 for unlimited).",
    )
    parser.add_argument("--no-exports", action="store_true", help="Skip writing Excel exports.")
    parser.add_argument("--no-css", action="store_true", help="Skip copying style.css alongside HTML output.")
    args = parser.parse_args()

    config = GeneratorConfig(
        distance=args.distance,
        results_per_page=args.results_per_page,
        max_days_old=args.max_days_old,
        sort_by=args.sort_by,
        sleep_seconds=args.sleep_seconds,
        request_timeout=args.request_timeout,
        max_pages=None if args.max_pages is None or args.max_pages <= 0 else args.max_pages,
        write_exports=not args.no_exports,
        copy_css=not args.no_css,
    )

    template_markup = TEMPLATE_HTML.read_text(encoding="utf-8") if TEMPLATE_HTML.exists() else None

    all_outputs: List[Dict[str, Path]] = []
    session = requests.Session()
    try:
        for loc in LOCATIONS:
            paths = generate_for_location(
                session=session,
                config=config,
                template_markup=template_markup,
                where=loc["where"],
                label=loc["label"],
            )
            all_outputs.append(paths)
    finally:
        session.close()

    # Optional: write a hub page linking to all city pages
    try:
        links = []
        for p in all_outputs:
            slug = p["slug"]
            label = p["label"]
            target = "index.html" if p["injected_html"].exists() else "standalone.html"
            links.append(f'<li><a href="./{slug}/{target}">{html.escape(label)}</a></li>')

        hub = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>NC Careers Hub — Cities</title></head>
<body style="font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;line-height:1.5;padding:24px;">
<h1>NC Careers Hub — Cities</h1>
<p>Choose a city page:</p>
<ul>
{''.join(links)}
</ul>
</body></html>"""
        (OUT_DIR / "index.html").write_text(hub, encoding="utf-8")
        print(f"🗂  Wrote hub → {OUT_DIR / 'index.html'}")
    except Exception as e:
        print(f"⚠️ Could not write hub page: {e}")


if __name__ == "__main__":
    main()
