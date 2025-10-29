# Job Card Layout Contract

## Contents
- [Purpose](#purpose)
- [CSS Contract](#css-contract)
- [Regeneration Notes](#regeneration-notes)

## Purpose
Anchoring the “Job Posting” button at the bottom of every job card keeps the CTA in a predictable place, regardless of how much text the listing carries. This change prevents short cards from floating the link halfway up the tile and keeps tall cards from pushing the button off screen.

## CSS Contract
- `.title-card` now uses `padding: 1.4rem 1.9rem 4.4rem` so there is dedicated space for the button. Do not trim this padding; the extra bottom inset is what prevents content from colliding with the CTA.
- `.title-card > *:not(.card-actions)` must remain `position: relative` with `z-index: 1` so the gradient overlay stays behind the content while letting the button opt out.
- `.card-actions` is absolutely positioned (`left/right: 1.9rem`, `bottom: 1.4rem`) and requires the surrounding card to keep `position: relative`. Retain the centered flex layout if you tweak button styling.

## Regeneration Notes
- The template (`templates/index.html`), shared sheet (`style.css`), fallback inline CSS inside `main.py`, and every checked-in city page under `dist/*` share this contract. Any further generator changes should update all four surfaces so the repo stays self-consistent.
- If the Adzuna payload ever omits a redirect URL, leave the existing `<div class="card-actions">` in place and render a disabled button to preserve the reserved space.
