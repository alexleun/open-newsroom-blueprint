# Minimal Python starter kit (5 minutes)

This folder is the smallest runnable version of the blueprint's **editorial contracts**:

```text
sources.json (3 public feeds) ──► digest.py ──► candidate JSON (digest contract)
samples/2026-12-19.md ──► save.py ──► validated, safe HTML + upserted JSON + preview page
```

It uses **only the Python 3 standard library** (no pip installs, no API keys) and intentionally omits the database, classifier, translation, locale packs, and editorial skills. Read it as a working reference for the two commands defined in [`docs/02-system-architecture.md`](../../docs/02-system-architecture.md) §4; then swap in your own stack.

## Try it

From this folder:

```bash
cd examples/minimal-python

# 1. Fetch 3 feeds and print a digest-contract candidate pool (UTC times by default)
#    --date is optional: omitted, it defaults to today in --timezone.
python3 digest.py --limit=3 --pretty

# Optional flags: --date=YYYY-MM-DD --timezone=America/Bogota --limit=5
# Save the JSON to a work file for a fresh editorial session
mkdir -p /tmp/blueprint-demo
python3 digest.py --date="$(date -u +%F)" --limit=3 --pretty > /tmp/blueprint-demo/digest.json

# 2. Save the synthetic sample edition (static fixed-date demo file: validates frontmatter,
#    escapes raw HTML, upserts — no network needed)
python3 save.py --file=samples/2026-12-19.md

# 3. Inspect the stored edition / open the preview
python3 save.py --show=2026-12-19
# open data/preview/2026-12-19.html in a browser (desktop and phone layouts included)
```

> **About `--date` in this starter:** `digest.py` returns the latest candidates per category and uses `--date` (optional, defaults to today) as edition metadata. It does not discard feed items older than that date, so copying the command weeks later still returns current feed items. A production digest filters by the edition-day window; see [`docs/09-ingestion-and-edition.md`](../../docs/09-ingestion-and-edition.md).

Re-running `save.py` with the same date **replaces** that edition in `data/editions.json` (upsert, no duplicate). Embedded HTML in Markdown is escaped, not executed. The save command never calls an AI model.

## What each file is

| File | Role |
| --- | --- |
| `sources.json` | Three illustrative public feeds (BBC World, NASA, The Guardian Culture), categories, source slug/language/default category. Replace with your own. |
| `digest.py` | Fetches feeds (RSS 2.0 / RSS 1.0 / Atom via XML local names), strips summary markup, deduplicates canonical URLs, groups by default category, prints digest-contract JSON. Feed failure on one source is a warning, not a crash. |
| `save.py` | Frontmatter validation (`date`, `generated_at`, `source_articles`, `title`), safe Markdown subset rendering, local JSON upsert, preview HTML writer. `--show DATE` verifies. |
| `template.html` | Broadsheet-style preview page used by the synthetic demo screenshot; not part of the production contract. |
| `samples/2026-12-19.md` | Clearly labelled **synthetic** demo edition showing the daily skeleton roles. Not real news. |
| `data/` (gitignored) | Runtime output from your local runs (`editions.json`, `preview/`). |

## What is deliberately missing (and where to find it)

- **Locale/language output** — this demo prints metadata labels in English; see [`templates/locale-packs/`](../../templates/locale-packs/) and [`docs/08-language-and-localization.md`](../../docs/08-language-and-localization.md) for the real language layer.
- **Classification, topics, translation, photo desk** — see [`docs/06-category-classification.md`](../../docs/06-category-classification.md), [`docs/07-topic-layer.md`](../../docs/07-topic-layer.md), [`docs/08-language-and-localization.md`](../../docs/08-language-and-localization.md), [`docs/11-photo-desk.md`](../../docs/11-photo-desk.md).
- **Editorial skills** — point your agent at [`skills/daily-editor/SKILL.md`](../../skills/daily-editor/SKILL.md) and bind `{{DIGEST_COMMAND}}` to `python3 digest.py` and `{{SAVE_COMMAND}}` to `python3 save.py`.
- **Scheduling, delivery, security** — see [`docs/13-automation-and-delivery.md`](../../docs/13-automation-and-delivery.md) and [`docs/14-operations-and-security.md`](../../docs/14-operations-and-security.md).

## Notes

- `digest.py` returns the latest items per category and uses `--date` as edition metadata; a production digest filters precisely by edition-day window and applies locale translation fields. The JSON shape is compatible.
- The three feeds are examples only; verify availability and terms before using them in production. Rate-limit/respect publisher terms and never republish full feed content.
- Tests were run on Python 3.13, Linux.
