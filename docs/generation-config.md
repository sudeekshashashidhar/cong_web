# Generation Configuration

- [Key Improvements](#key-improvements)
- [Runtime Flags](#runtime-flags)
- [Disabling Outputs](#disabling-outputs)
- [API Tuning Examples](#api-tuning-examples)

## Key Improvements
- `main.py` now reuses a single `requests.Session` across city runs, avoiding redundant TCP handshakes.
- The Adzuna template HTML is read once per execution and reused, eliminating repeated disk I/O.
- All API pacing values (distance, sleep interval, timeout, page limit) are surfaced via command-line flags for quick experimentation.

## Runtime Flags
Run the generator with custom parameters:

```bash
uv run python main.py --distance 25 --results-per-page 75 --max-days-old 3 --sleep-seconds 2.5
```

Available switches:

- `--distance`: Miles radius around each city (default `15`).
- `--results-per-page`: Adzuna page size (default `50`).
- `--max-days-old`: Restrict listings to recent days (default `1`).
- `--sort-by`: Pass-through Adzuna sorting key (default `date`).
- `--sleep-seconds`: Delay between page fetches to keep API usage polite (default `5`).
- `--request-timeout`: Per-request timeout in seconds (default `30`).
- `--max-pages`: Hard cap on pages per city (default `8`; pass `0` for unlimited). Use to sample partial data quickly.

## Disabling Outputs
- `--no-exports` skips writing the per-city Excel workbooks.
- `--no-css` prevents copying `style.css` into each city folder. Useful when serving over a shared asset pipeline.

## API Tuning Examples
- Sample each metro lightly for smoke tests:
  ```bash
  uv run python main.py --max-pages 1 --sleep-seconds 0.5 --no-exports
  ```
- Expand reach for a deep crawl:
  ```bash
  uv run python main.py --distance 40 --results-per-page 100 --max-days-old 7 --max-pages 0
  ```
