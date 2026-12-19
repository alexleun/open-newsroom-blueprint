# 09 · Ingestion and edition

This document covers the supply side and reading rhythms: where stories come from, how they are normalised and stored, when fetching runs, and how the fast/archive/private layers behave.

## 1. Source registry

Every publisher is one registry record and the single source of truth for fetching and the public source directory:

| Field | Meaning |
| --- | --- |
| `slug` | Stable unique identity (never change when editing name/feed; existing articles stay attached). |
| `name`, `short_name` | Display name and compact attribution name. |
| `website_url`, `rss_url` | Publisher site and feed link (verify; keep visible in public directory). |
| `language` | Content language tag(s); drives conversion/translation policy. |
| `default_category` | Fallback desk when classifier/rules have no strong answer; also the directory's label. |
| `region` | Public grouping region (any region set; first-class regions are not buried inside "rest of world"). |
| `weight` | Editorial weight/ordering hint, balanced across regions. |
| `enabled` | Disabled sources are not fetched and not shown publicly. |
| `translate` | Whether non-edition-language content should be queued for translation. |
| `health`, `last_fetch_at`, `last_ok_at`, `last_error`, `last_item_count`, `consecutive_failures` | Observable status for editor/operator. |

Source policy:

- Prefer publishers with a stable feed and clear original link.
- Keep local sources visible by weight while balancing global regions.
- A failing feed must never block the rest of the edition.
- Verify links at build/seed time; if a feed is retired, replace or disable it — do not silently remove source links from existing stories.
- Do not scrape full article bodies for publication; feed summaries and original links are the basis. (See optional private full-text mode below.)
- Seed data is idempotent: editing descriptive fields updates them while preserving editorial state such as `enabled`/health; insert missing settings only.

## 2. Feed ingestion

1. **Scheduled non-overlapping runs** — automatic jobs use a lock (`flock` or equivalent) so two runs never overlap; a failing run completes or aborts without leaving the edition unusable; existing stored pages remain servable during ingest.
2. **Format support by content sniffing** — accept RSS 2.0, RSS 1.0/RDF, and Atom; determine format from the response body (document element), not the Content-Type header (publishers sometimes serve valid RDF/Atom as `text/html`). Namespace-agnostic local-name XPath or equivalent.
3. **Parallel retrieval** — fetch enabled feeds in one concurrent cycle with per-handle connect/total timeouts, bounded redirects, compression, and a descriptive user agent. Isolate per-feed failures and record them; bound total wall-clock time. Concurrency should be tuned low enough for small hosts/DNS reliability.
4. **Normalisation** — each accepted item becomes: source, canonical publisher URL, title, plain-text summary (HTML markup/scripts stripped, entities decoded, readable text preserved), original publication time (UTC), detected language, optional image reference, optional body if feed carries substantial content. Handle missing publication time with a defined fallback that does not break ordering.
5. **Deduplication** — identify an article by canonical publisher URL with query tracking parameters and fragment removed; hash it (e.g., SHA-1) and enforce uniqueness. Re-seen items update title/summary/image/time rather than duplicate; different URLs from the same publisher are separate stories.
6. **Import window and per-feed cap** — ignore items older than the configured window; accept at most the configured cap per feed per run, preferring the newest. This stops a high-volume publisher flooding the edition.
7. **Source health and run logs** — for every source record healthy/empty(warning)/failed with timestamps, item count, concise error. Record one fetch-log row per run: start/finish/duration, totals, OK/failed feeds, items seen/new/updated/converted/deferred, errors JSON, and per-feature counters (classification/photo calls/tokens if enabled).
8. **Manual fetch** — a CLI exists for operators that prints the same summary, supports limiting to specific source slugs, and always bypasses the schedule gate. It exits non-zero only when a run cannot start at all; per-feed failure is in the log.

## 3. Time and scheduling

- **Store UTC, display edition time.** All timestamps stored/compared in UTC; the edition timezone governs formatting, day boundaries, edition keys, schedule windows, and day grouping. The 24h window computed in UTC and displayed in edition time must agree.
- **Schedule gate** — timers may fire at fixed ticks; a gate decides whether a tick may fetch based on edition timezone weekday/weekend, holiday calendar (optional, with local override file for substitution days), and configured windows. Every skip is logged with a reason; manual command bypasses the gate.
  - Reference: weekdays non-holiday allowed in evening/morning windows; weekends and public holidays allowed daytime+evening. Configure your own windows around when the reader actually reads; fetching every 10 minutes all day is usually wasted.
- **Persistent catch-up** — after boot, missed runs catch up only if the current time is inside an allowed window; a weekday-morning catch-up is skipped. Randomised delay absorbs timer jitter.
- **Locks** — ingest, editorial generation, photo collection, and saves each hold a lock so a timer + manual run cannot race.
- **Holidays** — optional Python `holidays`-style package or JSON calendar covering the current year plus local overrides; failure logs a warning and falls back to overrides.

## 4. Reading modes on the website

The site is built from the same stored articles with clear separation:

- **Front page (fast)** — composed, not infinite: masthead/date/edition metadata in locale pack, ticker (only continuous animation; respects `prefers-reduced-motion`), lead with hero + side stories, international section before home section, home desk, business/technology/science, culture/entertainment/life, culture-magazine teaser, topic block, photo-album teaser, right rail (weather, latest 24h, archive index, newsroom note), footer. Draws from the last 24 hours; sections with no eligible story collapse without leaving empty headings/rules. Lead selection prefers recent, enabled source, global consequence, with image/placeholder. International not subordinate to home.
- **Rolling 24h** — title/count, last-update time in edition timezone, category filters, archive link, stories grouped by hour newest first (time, category, publisher, headline, summary, source link, thumbnail), empty state route to archive.
- **Category desk** — 24h/7d/all filters, count, pagination without repeats.
- **Article** — breadcrumb, kicker, headline, summary, source/time/reading time/views, language badge, topic tags, hero image with caption/credit, translation notice + original title (when translated), body paragraphs (optional drop cap), publisher copyright note, source box with prominent original link, share/related/archive link. Unknown/disabled IDs return 404 with route back.
- **Archive** — month index with per-day counts, day view, previous/next day, category filter; rows show date, headline, category, publisher.
- **Search** — keyword + optional category + date range over titles/summaries (and bodies/translations where present), escaped `LIKE`/appropriate index, result count, highlight, pagination, empty state. Note: many DBs lack Chinese ngram full-text; use safe `LIKE` or an appropriate index for the language.
- **Sources directory** — enabled publishers grouped by region with counts, filters including each first-class region, cards with name/region/language/default category/stored count/last update/publisher link/feed link; disabled hidden; credible editorial presentation, not an admin table.
- **About** — concept, source policy, language policy, technical note, copyright.
- **RSS + freshness endpoint** — valid feed with publisher attribution; lightweight JSON endpoint so an open page can offer a dismissible "new stories" banner without covering content permanently.
- **Responsive and print** — no page-level horizontal scroll or overlapping content at phone width; horizontal-scroll nav; fixed image aspect ratios (e.g., lead 16:9, cards 3:2, photo desk 4:3, thumbnails 1:1) cropped not stretched; print removes nav/rail while keeping article/title/publisher/date.
- **Missing images** — designed SVG/card placeholder with category colour and source name (reference text: "file picture" in the locale language), never a broken icon or empty grey rectangle; captions/credits small and quiet.

## 5. Optional private on-demand full text

The reference's private single-reader edition added full-text reading on demand. This is **not** a publication feature and must be configured deliberately:

1. If a feed already carries a substantial body (`content:encoded` ≥ threshold), store that body with `extractor=feed` and do not fetch the publisher page.
2. Otherwise, on first article open only, fetch the publisher page once (timeouts, redirects, user agent), extract main text via a readability/trafilatura-style extractor with a paragraph-density fallback, store **plain text with paragraph breaks**; never render publisher HTML.
3. Cache and lock per article: concurrent opens trigger one fetch; later views read cache; a quiet retry/refresh action re-fetches.
4. Failure handling: 401/403/login/paywall markers → `blocked`; timeout/HTTP error → `failed`; fetched but no content → `empty`. Show feed summary + original link + retry note; never bypass paywalls/logins/anti-bot.
5. Full-text search joins bodies; title/summary search still works when no body exists.
6. Boundaries: on-demand only, no background mass crawl of unopened articles, not for republication, respect publisher terms, store locally, LAN-only/private default. If your use case is public, skip this layer and keep summary + link.

## 6. Images and media

- Feed images first; optionally discover publisher `og:image` where allowed.
- For public cards/articles, either hotlink with fallback placeholder or cache locally; for photo albums, **always cache locally** and serve through a safe media endpoint keyed by content hash (no remote URLs in album pages, no path input from request). Missing cached file falls back to placeholder while caption/credit remain.
- Crop to fixed ratios, never stretch; thin borders around hero images where design calls for it.
- No broken images, no empty grey boxes without designed caption/placeholder.

## 7. Disabling desks reversibly

If the publisher opts out of a desk (the reference disabled sport and its four dedicated sources), implement it as configuration/state, not deletion:

- set category `enabled=0` and its dedicated sources `enabled=0` (or equivalent config);
- every public query joins enabled categories/sources, so disabled content disappears from front page, rolling, category desks, archive, search, RSS, latest endpoint, topic surfaces, and direct article URLs (404);
- rows remain so re-enabling restores content without a data restore; re-run topic tagging after toggling.
