# 11 · Photo desk

The reference photo channel replaced an automatic "recent images" grid with **curated albums** built from a screened candidate pool. A decision model's role is to answer typed questions about each image; deterministic code maps the answers to `shortlist`, `review`, or `rejected` using configured thresholds and a review band; a human editor composes albums. This document distils the screening method, verdict logic, evaluation gate, and album discipline.

## 1. Why two layers

- **Screening** removes obvious non-photos (logos, ads, anime promo art, charts, screenshots, stock-style decoration), off-topic images, low-quality images, low-news-value images, and graphic content — auditable, cached, budgeted, never touching published albums.
- **Curation** is editorial: choose one subject/thread, write factual captions, credit the publisher, pick cover/order, publish as draft first. Automatic scoring never writes captions or decides the album's story.

An unfiltered image feed is an anti-pattern: culture/entertainment/anime feeds are dominated by promotional art and logos, which screening should reject. The channel needs editor override (an editor may still choose a `review` or even rejected candidate for a stated reason), per-section reporting, and honest empty states because not every desk yields usable photos.

## 2. Candidate collection

- **Window** — recent articles only (reference default 48 h), enabled sources and categories, non-empty `image_url`, not already scored with the same inputs.
- **Caps** — per-source cap (reference 3 per run) so one publisher cannot dominate; total per-run limit (reference 60) so budget stays bounded.
- **Deduplication** — normalise image URLs (scheme/host lowercase, drop fragment and tracking params) and hash prepared bytes; duplicate URL or byte-identical image collapses to the first/newest candidate; skip already-scored cache keys before downloading.
- **Locking** — a collection lock prevents overlapping runs; a second run reports and exits.
- **Refusal when unavailable** — if scoring is disabled, key missing, or not configured, `--collect` reports `disabled` / `no_key` / `not_configured` with non-zero exit and makes no downloads/model calls; albums/pages stay working.

## 3. Image preparation and cache

For each candidate before scoring:

1. Download over HTTP(S) with connect/total timeouts, capped redirects, content-type check, and streaming byte cap (reference 12 MiB); abort on 403/timeout/non-image with a recorded reason (`http_403`, `download_timeout`, `bad_content_type`, etc.). Failed rows are retried after a cooldown (reference 24 h) only with `--retry-failed`.
2. Decode with GD/Pillow/etc.; apply EXIF orientation upright; flatten alpha on white; re-encode as JPEG at configured quality, long side ≤ configured max (reference 1280 px), metadata dropped by re-encode.
3. Small images: upscale to the model minimum side (reference 280 px) only if the resulting long side stays within the model max (reference ~1568 px); otherwise reject as too small.
4. Store content-addressed at `<media_dir>/<sha256>.jpg` (directory outside web root, mode 0750; files 0640); sha256 of final JPEG is the image hash used everywhere. Existing files reused.

Public media endpoint (`photo-media.php?h=<sha256>` or framework equivalent) accepts only a strict 64-hex hash, resolves under the media dir, streams JPEG with immutable caching/ETag/`nosniff`/`Content-Length`, and returns 404 for anything malformed/missing. It never accepts paths from the request.

## 4. Decision-model questions

One image per request (avoids cross-image state and keeps payload under gateway limits), with image asset + only source name, title, and truncated feed summary — **never full article body or reader data**. Question wording/options/score descriptions live in one versioned file (see [`templates/photo-criteria.example.json`](../templates/photo-criteria.example.json)); `question_version` changes whenever wording/thresholds/model change.

Reference questions:

| Question | Type | What it asks |
| --- | --- | --- |
| `is_news_photo` | Noul (probability of true) | Is this a real photographic news image of a person/place/object/event tied to a reported story, rather than a logo, icon, ad graphic, chart, screenshot, illustration, meme, or generic decorative stock image? |
| `matches_story` | Noul | Does the image depict the people/place/object/event the article reports, not an unrelated or loosely themed scene? |
| `visual_quality` | Score (0–4 continuous) | How strong is it as a large newspaper photograph? Levels: unusable / weak / acceptable / strong / exceptional. |
| `news_value` | Score (0–4) | How much does it add to understanding the reported story? Levels: nothing / little / some / substantial / essential. |
| `distressing` | Noul | Graphic content a general audience would find distressing: visible corpses, severe injury, blood, graphic violence, nudity, identifiable child in harmful/exploitative situation. |
| `section` | Choice over enabled category slugs | Which newspaper section does the image belong to (image content, independent of article category)? |

Store raw answers JSON (probabilities/score distributions) with model, question version, token usage, latency; store article content hash (source+title+summary) and a unique cache key over article id, normalised image URL, image hash, content hash, model, question version. Unchanged reruns make zero model calls.

## 5. Verdict truth table (code, not the model)

Thresholds and margins are configuration. Reference defaults (provisional until the evaluation set sets them from evidence):

- shortlist thresholds: `is_news_photo ≥ 0.70`, `matches_story ≥ 0.70`, `visual_quality ≥ 2.50`, `news_value ≥ 2.00`, `distressing_max = 0.50` (must be `< 0.50`);
- review margins: `noul_margin = 0.10`, `score_margin = 0.25`.

For each gate, define reject floor `t - margin` and safe line `t + margin`:

- **shortlist** — every gate is at or above its threshold **and** outside the upper review band (`noul ≥ t + margin`, `score ≥ t + margin`) and `distressing < distressing_max`.
- **rejected** — `distressing ≥ distressing_max`, or any gate strictly below `t - margin`; record the first failing gate.
- **review** — everything else, including passes inside the upper band and failures inside the lower band.

The review band catches borderline cases like visual score 1.99 against a 2.0 threshold: with a 0.25 margin it becomes `review`, not `rejected`. `--explain=ARTICLE_ID` prints stored candidate, decoded answers, gate table (value, threshold, margin, status), and the verdict the current thresholds produce. Thresholds/margins are tuned only from the labelled evaluation and recorded.

## 6. Evaluation gate

Before trusting automatic shortlists:

1. Build a labelled CSV with columns `article_id,image_url,label` (or `label_final`), labels `acceptable | review | reject`, using real candidate images across sections.
2. Run the same preparation/scoring/verdict code as production (works while `ai.enabled` is still `false`, uses the photo ledger, writes no candidate rows).
3. Report confusion of labels vs verdicts, shortlist count and **precision** (gate pass reference: precision ≥ 0.90), review-band capture of acceptable images, rejects by failing gate, failed downloads, per-section results, token/latency totals, model/question version, thresholds, and per-row details.
4. Re-run the gate on the same labelled set after any model, question wording, threshold, or margin change before enabling automatic shortlisting. Record limitations (pilot size, section imbalance, prompt leakage, etc.).

Reference pilot: 45 downloaded feed images from 31 sources; verdicts 9 shortlist, 7 review, 29 rejected; reject reasons 14 not a news photo, 6 low visual quality, 5 low news value, 4 off-topic; 2 of 47 downloads failed with CDN 403; average ~2,539 input tokens and 0.6 s per request. These are directional, not a formal gate.

## 7. Budget, isolation, and failure handling

- Photo scoring has its **own call ledger/table** and its own hourly/daily call limits, max items per run, retries/backoff, rate-limit pause, auth pause, and circuit breaker. It must never consume the classification budget or trip the classifier's breaker.
- `ai.enabled` defaults `false` in sample config; enable only after the evaluation gate passes. Missing key or disabled scoring leaves stored albums untouched and refuses collection cleanly.
- On timeouts/5xx retry a small number of times with backoff; on 429 honour `Retry-After` and pause; on auth errors pause until configuration fixed; budget exhaustion stops the run and leaves remaining candidates for later. Failures leave candidates eligible for next run.
- Captions are never generated by the screening model; a decision model is not a writer. Album authoring is human/editorial JSON.

## 8. Album authoring and public presentation

Schema (exact rules in [`docs/10-editorial-products.md`](10-editorial-products.md) §4 and [`templates/markdown/photo-album.sample.json`](../templates/markdown/photo-album.sample.json)):

```json
{
  "slug": "yyyy-mm-dd-album-slug",
  "title": "Localized album title",
  "standfirst": "Two or three sentences of editor's introduction.",
  "theme": "category-slug-or-null",
  "status": "draft",
  "published_on": "YYYY-MM-DD",
  "cover_position": 1,
  "items": [
    {
      "article_id": 12345,
      "caption": "What the photo shows, who/where, and why it matters. Factual only.",
      "credit": "Photo credit: Photographer / Agency / Publisher"
    }
  ]
}
```

Editorial checklist:

- One album = one clear subject or visual thread; typically 6–10 photos; not a dump of every image from a source.
- Prefer `shortlist` or `review` candidates; spread across sources; no single publisher dominating. An editor may override a rejected candidate with a clear reason recorded in the editorial notes.
- Every item has a specific caption and mandatory credit; source/publisher links appear automatically on the album page.
- No logos, promotional artwork, screenshots, generic stock pictures, or graphic/distressing images unless a deliberate public-interest case is documented.
- Captions factual: describe what is visible or verified by the linked report; never invent who is in the photo.
- Check related article link resolves, source/category still enabled, and image cached; a failed download aborts the save with a clear reason.
- Drafts are stored and visible to CLI `--list`/`--show` but never public. Re-save with `"status": "published"` to publish, draft to unpublish. `--delete=SLUG --yes` removes album/items without deleting articles or shared media; without `--yes` refuses.
- Save/upsert in one transaction; invalid file/unknown article/theme/missing caption or credit/image failure leaves existing stored album unchanged; re-saving same slug replaces all fields/items/order atomically.

## 9. Copyright, privacy, and sensitive content

- Every album and item keeps publisher name, credit, and original link visible; quiet notice that image copyright belongs to original publishers; never imply the site is the photographer/publisher.
- Serve cached local derivatives for albums; do not hotlink publisher image URLs in album/channel HTML; prepared derivatives drop EXIF/metadata.
- Missing cached file renders designed "file picture"/placeholder with category colour and source name while caption/credit stay visible; never broken image icon.
- Distressing flag routes sensitive images away from automatic shortlist (`distressing ≥ threshold` → review/reject, never shortlist). A human decides any public-interest exception.
- If a publisher asks for removal, takedown the album item/album and remove cached media if not shared; keep a record of the request per your policy.
