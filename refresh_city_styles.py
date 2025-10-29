from __future__ import annotations

import os
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
HOME_PAGE = ROOT / "home.html"


OLD_HEADER_BLOCK = (
    "    header {\n"
    "      padding: 2.5rem 1.5rem 2rem;\n"
    "      background: linear-gradient(145deg, #102b5d, #15407c, #2463eb);\n"
    "      color: #fff;\n"
    "      text-align: center;\n"
    "    }\n"
)

NEW_HEADER_BLOCK = (
    "    header {\n"
    "      padding: 3.2rem 1.5rem 2.6rem;\n"
    "      background: linear-gradient(145deg, #102b5d, #15407c, #2463eb);\n"
    "      color: #fff;\n"
    "      display: flex;\n"
    "      flex-direction: column;\n"
    "      align-items: center;\n"
    "      gap: 1.1rem;\n"
    "      text-align: center;\n"
    "    }\n"
)

OLD_HEADER_H1 = (
    "    header h1 {\n"
    "      margin: 0;\n"
    "      font-size: clamp(2rem, 2.6vw + 1rem, 3rem);\n"
    "    }\n"
)

NEW_HEADER_H1 = (
    "    header h1 {\n"
    "      margin: 0;\n"
    "      font-size: clamp(2.6rem, 3.8vw + 1.2rem, 4rem);\n"
    "      letter-spacing: -0.02em;\n"
    "    }\n"
)

OLD_HEADER_P_TO_MAIN = (
    "    header p {\n"
    "      margin: 0.75rem auto 0;\n"
    "      max-width: 60ch;\n"
    "      color: #dce7ff;\n"
    "    }\n\n"
    "    main {"
)

NEW_HEADER_P_TO_MAIN = (
    "    header p {\n"
    "      margin: 0.5rem auto 0;\n"
    "      max-width: 60ch;\n"
    "      color: #e5edff;\n"
    "      font-size: 1.05rem;\n"
    "    }\n\n"
    "    .home-button {\n"
    "      align-self: flex-start;\n"
    "      display: inline-flex;\n"
    "      align-items: center;\n"
    "      gap: 0.4rem;\n"
    "      padding: 0.6rem 1.35rem;\n"
    "      border-radius: 999px;\n"
    "      border: 1px solid rgba(255, 255, 255, 0.55);\n"
    "      background: rgba(255, 255, 255, 0.18);\n"
    "      color: #fff;\n"
    "      text-decoration: none;\n"
    "      font-weight: 600;\n"
    "      font-size: 0.95rem;\n"
    "      letter-spacing: 0.02em;\n"
    "      transition: background 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;\n"
    "    }\n\n"
    "    .home-button:hover {\n"
    "      background: rgba(255, 255, 255, 0.28);\n"
    "      transform: translateY(-2px);\n"
    "      box-shadow: 0 14px 32px rgba(15, 31, 62, 0.24);\n"
    "    }\n\n"
    "    main {"
)

OLD_TITLE_GRID = (
    "    .title-grid {\n"
    "      display: grid;\n"
    "      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));\n"
    "      gap: 1.25rem;\n"
    "    }\n"
)

NEW_TITLE_GRID = (
    "    .title-grid {\n"
    "      display: grid;\n"
    "      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));\n"
    "      gap: 1.8rem;\n"
    "    }\n"
)

OLD_TITLE_CARD = (
    "    .title-card {\n"
    "      background: var(--card);\n"
    "      border-radius: var(--radius);\n"
    "      padding: 1.25rem 1.4rem;\n"
    "      box-shadow: var(--shadow);\n"
    "      border: 1px solid rgba(36, 99, 235, 0.08);\n"
    "      font-weight: 600;\n"
    "      color: var(--text);\n"
    "    }\n"
)

NEW_TITLE_CARD = (
    "    .title-card {\n"
    "      background: linear-gradient(155deg, rgba(255, 255, 255, 0.97), rgba(212, 224, 255, 0.65));\n"
    "      border-radius: var(--radius);\n"
    "      padding: 1.4rem 1.9rem;\n"
    "      box-shadow: 0 22px 45px rgba(15, 31, 62, 0.14);\n"
    "      border: 1px solid rgba(36, 99, 235, 0.18);\n"
    "      position: relative;\n"
    "      overflow: hidden;\n"
    "      transition: transform 0.2s ease, box-shadow 0.2s ease;\n"
    "      min-height: 220px;\n"
    "      display: flex;\n"
    "      flex-direction: column;\n"
    "      gap: 0.75rem;\n"
    "    }\n\n"
    "    .title-card::before {\n"
    "      content: \"\";\n"
    "      position: absolute;\n"
    "      inset: 0;\n"
    "      background: radial-gradient(circle at top right, rgba(36, 99, 235, 0.22), transparent 58%);\n"
    "      opacity: 0.9;\n"
    "    }\n\n"
    "    .title-card > * {\n"
    "      position: relative;\n"
    "      z-index: 1;\n"
    "    }\n\n"
    "    .title-card:hover {\n"
    "      transform: translateY(-6px);\n"
    "      box-shadow: 0 28px 65px rgba(15, 31, 62, 0.22);\n"
    "    }\n\n"
    "    .card-title {\n"
    "      margin: 0 0 0.6rem;\n"
    "      font-size: 1.22rem;\n"
    "      font-weight: 700;\n"
    "      color: #102b5d;\n"
    "      letter-spacing: -0.01em;\n"
    "    }\n\n"
    "    .card-company {\n"
    "      margin: 0 0 0.45rem;\n"
    "      font-weight: 600;\n"
    "      color: var(--accent);\n"
    "    }\n\n"
    "    .card-location {\n"
    "      margin: 0 0 0.75rem;\n"
    "      color: var(--muted);\n"
    "      font-size: 0.98rem;\n"
    "    }\n\n"
    "    .card-category {\n"
    "      margin: 0;\n"
    "      font-size: 0.85rem;\n"
    "      font-weight: 600;\n"
    "      text-transform: uppercase;\n"
    "      letter-spacing: 0.04em;\n"
    "      color: rgba(16, 43, 93, 0.86);\n"
    "    }\n"
)

OLD_CARD_ACTIONS = (
    "    .card-actions {\n"
    "      margin-top: 1.1rem;\n"
    "    }\n"
)

NEW_CARD_ACTIONS = (
    "    .card-actions {\n"
    "      margin-top: auto;\n"
    "      padding-top: 0.5rem;\n"
    "      display: flex;\n"
    "      justify-content: center;\n"
    "    }\n"
)


def replace_once(text: str, old: str, new: str) -> tuple[str, bool]:
    if old not in text:
        return text, False
    return text.replace(old, new, 1), True


def ensure_home_link(text: str, link: str) -> tuple[str, bool]:
    changed = False
    if 'class="home-button"' in text:
        pattern = r'class="home-button" href="[^"]+"'
        new_attr = f'class="home-button" href="{link}"'
        text, subs = re.subn(pattern, new_attr, text, count=1)
        if subs:
            changed = True
    else:
        injection = f'<header>\n    <a class="home-button" href="{link}">← Back to Home</a>\n    <h1>'
        if '<header>\n    <h1>' in text:
            text = text.replace('<header>\n    <h1>', injection, 1)
            changed = True
    return text, changed


def update_page(path: Path) -> bool:
    html = path.read_text(encoding="utf-8")
    if "North Carolina Careers Hub — Generated Titles" not in html:
        return False

    changed = False

    for old, new in (
        (OLD_HEADER_BLOCK, NEW_HEADER_BLOCK),
        (OLD_HEADER_H1, NEW_HEADER_H1),
        (OLD_HEADER_P_TO_MAIN, NEW_HEADER_P_TO_MAIN),
        (OLD_TITLE_GRID, NEW_TITLE_GRID),
        (OLD_TITLE_CARD, NEW_TITLE_CARD),
        (OLD_CARD_ACTIONS, NEW_CARD_ACTIONS),
    ):
        html, did = replace_once(html, old, new)
        changed = changed or did

    home_link = os.path.relpath(HOME_PAGE, path.parent).replace(os.sep, "/")
    html, did = ensure_home_link(html, home_link)
    changed = changed or did

    if changed:
        path.write_text(html, encoding="utf-8")
    return changed


def main() -> None:
    if not DIST_DIR.exists():
        raise SystemExit("dist folder not found")

    updated = []
    for html_path in sorted(DIST_DIR.rglob("*.html")):
        if update_page(html_path):
            updated.append(html_path)

    if updated:
        print("Updated", len(updated), "pages:")
        for path in updated:
            print(" •", path)
    else:
        print("No city pages required changes.")


if __name__ == "__main__":
    main()
