# Photo Desk Specification

## Purpose

Provides an optional screened photo-candidate pipeline with auditable typed model answers, deterministic verdicts and review band, separate budgets, and a human-curated album channel with local cached images, mandatory captions/credits, related-article/publisher links, and safe failure handling.

## Requirements

### Requirement: Candidate collection and deduplication

Screening SHALL collect recent image-bearing articles from enabled sources/categories within a configured window, cap candidates per source and per run, normalise image URLs, deduplicate by URL and byte-identical image content, skip unchanged cached candidates, and prevent overlapping collections with a lock. It SHALL refuse cleanly (non-zero, no downloads/model calls) when scoring is disabled, key missing, or not configured.

#### Scenario: Recent article with image
- **WHEN** collection runs and an eligible article inside the window has an image URL
- **THEN** it is queued as a candidate unless already scored with the same inputs.

#### Scenario: Duplicate image
- **WHEN** two articles carry the same image URL or byte-identical image content
- **THEN** only one is scored.

#### Scenario: Source cap reached
- **WHEN** one source has more eligible articles than its cap
- **THEN** only the cap is collected for that run.

#### Scenario: Scoring unavailable
- **WHEN** scoring is disabled or the key is absent
- **THEN** collection refuses without downloading images or calling the model and albums remain untouched.

### Requirement: Image preparation and local cache

Before scoring/display, images SHALL be downloaded with timeouts, redirect/size/content-type limits, decoded, oriented upright, flattened/converted to JPEG, resized within configured bounds, stripped of metadata, and stored content-addressed (sha256) under a non-public directory. Failed downloads/decodes SHALL be recorded with a reason and skipped for a cooldown unless retried explicitly.

#### Scenario: Convertible image
- **WHEN** a candidate image downloads as a supported raster format
- **THEN** an upright JPEG derivative within size limits is stored and its dimensions/checksum recorded.

#### Scenario: Failure recorded
- **WHEN** the publisher returns 403, times out, or sends undecodable/oversized data
- **THEN** the candidate is marked failed with a reason and no broken image is stored.

#### Scenario: Reuse cached file
- **WHEN** a candidate image's prepared bytes already exist in the cache
- **THEN** the existing file is reused.

### Requirement: Typed decision questions and privacy

The system SHALL score each prepared candidate with configured, versioned questions covering at least: whether it is a real news photograph, whether it matches the story, visual quality score, news-value score, distressing content, and section choice. Requests SHALL include only the image, source name, truncated title, and truncated feed summary — never full article bodies, reader data, or secrets.

#### Scenario: News photograph
- **WHEN** a candidate is a clear photograph of the people/place/event reported
- **THEN** stored answers record high news-photo and story-match probabilities and numeric quality/news-value scores, with the image section stored separately from the article's category.

#### Scenario: Logo or promo art
- **WHEN** a candidate is a logo, ad graphic, anime poster, chart, or screenshot
- **THEN** stored answers record low probability that it is a news photograph.

#### Scenario: Distressing content
- **WHEN** a candidate shows graphic injury, corpse, nudity, or exploitative child content
- **THEN** the distressing answer records high probability and the candidate cannot be automatically shortlisted.

### Requirement: Deterministic verdict thresholds and review band

The system SHALL map stored answers to `shortlist`, `review`, or `rejected` using configured thresholds and margins: shortlist requires every gate at/above threshold and outside the upper review band with distressing below max; rejected requires distressing at/above max or any gate strictly below threshold-minus-margin (recording the first failing gate); everything else, including near-threshold cases, is `review`. Thresholds SHALL be configurable without code changes and explainable per candidate.

#### Scenario: Passes all gates cleanly
- **WHEN** a candidate clears every shortlist threshold beyond its margin and is not distressing
- **THEN** its verdict is `shortlist`.

#### Scenario: Borderline near threshold
- **WHEN** an answer is within the review margin of a threshold
- **THEN** its verdict is `review`, not rejected or shortlisted.

#### Scenario: Clear failure
- **WHEN** a gate is strictly below threshold minus margin or distressing reaches max
- **THEN** its verdict is `rejected` with the failing gate recorded.

#### Scenario: Explain
- **WHEN** an operator explains a candidate
- **THEN** the output shows raw answers, each gate's value/threshold/margin/status, and the branch that produced the verdict.

### Requirement: Repeatable scoring, caching, and separate budget

Unchanged candidates SHALL reuse stored answers and make zero model calls; candidates SHALL be rescored when image, title/summary content hash, model, or question version changes. Photo scoring SHALL use its own call ledger and configurable hourly/daily/per-run budgets, retries/backoff, rate-limit pause, auth pause, and circuit breaker, separate from classification budgets; enabling automatic shortlisting SHALL require a recorded precision gate (reference: precision ≥ 0.90) on a labelled set, re-run after any model/question/threshold change.

#### Scenario: Unchanged rerun
- **WHEN** collection reruns with the same image, text, model, and question version
- **THEN** no new model call is made and stored verdicts are unchanged.

#### Scenario: Budget separation
- **WHEN** photo scoring exhausts its budget or hits a rate limit
- **THEN** it pauses/stops without consuming or breaking classification budgets or ingestion.

#### Scenario: Model change
- **WHEN** the model or question version changes
- **THEN** candidates are rescored under the new value and the gate is re-run before automatic shortlisting is trusted.

### Requirement: Album model and file-based authoring

Albums SHALL be stored with unique slug, title, optional standfirst, optional theme (enabled category slug or null), status draft/published, publication date, cover position, and ordered items referencing stored articles/cached images with non-empty caption and mandatory credit. Albums SHALL be composed from strict JSON files validated before write; unknown fields are rejected; re-saving the same slug replaces album/items transactionally; invalid files or image failures leave the previous album unchanged; saving never calls the model.

#### Scenario: Save album
- **WHEN** a valid album JSON is saved
- **THEN** the album, ordered items, cached local images, and cover are stored and the public URL is reported.

#### Scenario: Re-save same slug
- **WHEN** the same slug is saved with edits
- **THEN** the existing album and items are replaced without creating a duplicate.

#### Scenario: Missing credit/caption
- **WHEN** an item has an empty caption or credit
- **THEN** the save is refused and no album is stored.

#### Scenario: Draft hidden
- **WHEN** an album is saved as draft
- **THEN** it is stored/editable but excluded from channel listings, featured cover, counts, filters, and front-page teaser.

#### Scenario: Takedown
- **WHEN** an operator deletes an album with explicit confirmation
- **THEN** album/items are removed without deleting source articles or shared cached files; without confirmation the command refuses.

### Requirement: Public photo channel and album pages

`photos` channel SHALL list published albums newest first, feature the latest as cover on page 1 without theme filter, show earlier albums with cover/title/date/theme/photo count, support theme filter (enabled categories only; unknown slug 404; empty state), paginate, and hide drafts. Album page SHALL show breadcrumb, title, standfirst, date, theme link, count, cover/lead photo, remaining items in stored order, captions, credits, related article and publisher links, copyright notice, adjacent album links, and back link; unknown/draft slug returns 404. Images SHALL be served only from the local media endpoint using cached JPEGs; missing files fall back to the designed placeholder with caption/credit visible; remote publisher image URLs are never output on album/channel pages.

#### Scenario: Latest album featured
- **WHEN** at least one album is published
- **THEN** the newest is shown as the featured cover and earlier albums appear in descending order.

#### Scenario: Missing cached file
- **WHEN** a cached album image file is missing/unreadable
- **THEN** the page shows the designed placeholder while caption and credit remain visible.

#### Scenario: Invalid media request
- **WHEN** a media request has a malformed/unknown hash
- **THEN** the endpoint returns 404 without exposing files outside the media cache.

### Requirement: Front-page photo teaser and copyright

The front page SHALL show a teaser only from the latest published album with up to four photos, album title, link to album and channel; when none is published the block is omitted without headings. Every album/item SHALL keep publisher name/original link visible and a quiet copyright notice; no page SHALL imply the site owns the photograph.

#### Scenario: Teaser present
- **WHEN** a published album exists
- **THEN** the front page shows its teaser linking to album/channel.

#### Scenario: Copyright notice
- **WHEN** an album page renders
- **THEN** it states image copyright belongs to original publishers and links back to sources.

### Requirement: Editorial curation discipline

Album curation SHALL favour one clear subject/thread, typically 6–10 photos spread across sources, specific factual captions and credits, and no logos/promotional artwork/screenshots/generic stock/graphic images unless a documented public-interest exception; captions SHALL describe only visible/verified facts and never invent identities.

#### Scenario: Caption only verified facts
- **WHEN** an editor composes an album item
- **THEN** the caption describes only what is visible or supported by the linked report and includes a credit.
