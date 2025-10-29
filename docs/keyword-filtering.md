# Keyword Filtering

- [Overview](#overview)
- [Home-Page Workflow](#home-page-workflow)
- [City-Page Filter Logic](#city-page-filter-logic)
- [Quick Validation](#quick-validation)

## Overview
Keyword support relies on a lightweight query-string handoff. Visitors choose a city and optionally type a skill or job title. The home page forwards them to the static city HTML while appending `?q=<keywords>`. City pages were already shipping with a client-side filter that reads that parameter and hides cards that do not contain every search term.

## Home-Page Workflow
- The search form now includes a `Keyword or skill (optional)` input (`#keyword-search`).
- When the form submits, the JavaScript checks for a selected city, adds `?q=…` to the destination when the keyword is non-empty, and navigates the browser.
- Layout tweaks (`@media (min-width: 960px)`) keep the three fields aligned on larger viewports.

## City-Page Filter Logic
- `main.py` embeds a script at the bottom of every city page. It trims the `q` value, splits on whitespace, and compares each term against the card text.
- Matching cards remain visible; the rest get `display: none`.
- The script inserts a small status banner ahead of the grid to surface the active filter and match count, including a “Clear” link that strips the query string.

## Quick Validation
- Open `home.html` in a browser.
- Select a city and type a keyword (e.g., `nurse`).
- After navigation, verify the status banner appears and only matching job cards remain.
