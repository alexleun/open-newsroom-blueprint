# Ingestion Specification

## Purpose

Keeps the edition current by turning the enabled source registry into deduplicated, normalised, language-aware stories while recording source health and run metrics, with failures isolated and schedules controlled.

## Requirements

### Requirement: Non-overlapping scheduled runs

Scheduled ingestion SHALL be automatic and protected by a lock so two runs never execute concurrently; the site SHALL remain readable from stored stories while a run is in progress.

#### Scenario: Timer fires during an active run
- **WHEN** a scheduled interval elapses while a previous run is still executing
- **THEN** the new run exits/skips and the active run continues.

#### Scenario: Page during ingest
- **WHEN** a reader requests a page while ingestion is running
- **THEN** the page is served from already stored stories.

### Requirement: Feed format support by content sniffing

The system SHALL accept RSS 2.0, RSS 1.0 (RDF), and Atom feeds and determine the format from the response body/document element rather than the declared content type.

#### Scenario: Misdeclared feed type
- **WHEN** a valid RDF or Atom feed is served with `text/html`
- **THEN** it is parsed successfully.

#### Scenario: Malformed feed
- **WHEN** a response is not parseable
- **THEN** that source is marked failed and other sources in the run are unaffected.

### Requirement: Item normalisation

Each accepted item SHALL be reduced to a stable record with source, canonical URL, title, plain-text summary (markup stripped, entities decoded), original publication time in UTC, detected language, optional image reference, and optional body when the feed provides substantial content. Missing publication time SHALL use a defined fallback that does not break ordering.

#### Scenario: HTML in summary
- **WHEN** a feed summary contains tags, entities, and scripts
- **THEN** stored summary is readable plain text with no executable markup.

#### Scenario: Optional image
- **WHEN** an item exposes an image through enclosure, media element, or embedded image
- **THEN** the image reference is stored for the article page.

### Requirement: Deduplication and updates

The system SHALL identify an article by a canonical, tracking-parameter-free, fragment-free form of its publisher URL and SHALL NOT create a second article for the same URL. Repeated items with changed fields SHALL update the stored article.

#### Scenario: Republished item
- **WHEN** the same canonical URL appears in a later run
- **THEN** no duplicate is created and changed title/summary/image/time fields are updated.

#### Scenario: Tracking parameters differ
- **WHEN** the same story appears with different tracking query parameters or a fragment
- **THEN** it is treated as the same article.

#### Scenario: Different stories same publisher
- **WHEN** one publisher offers items with different canonical URLs
- **THEN** both are stored separately.

### Requirement: Import window, per-feed cap, and parallel fetch

The system SHALL fetch enabled feeds with bounded concurrency and per-feed timeouts, ignore items older than the configured import window, and accept at most the configured per-feed cap per run, preferring the newest. One feed's failure SHALL NOT block others.

#### Scenario: Stale item
- **WHEN** a feed item's original publication time is outside the import window
- **THEN** it is not stored.

#### Scenario: High-volume publisher
- **WHEN** a feed offers more items than the cap
- **THEN** only the newest permitted count is considered.

#### Scenario: One feed timeout
- **WHEN** one feed times out or returns 403
- **THEN** its health records the failure and all other feeds still complete.

### Requirement: Source health tracking

For every enabled source the system SHALL record most recent fetch outcome (healthy/empty warning/failed), last fetch time, last success time, item count, and concise error.

#### Scenario: Empty feed
- **WHEN** a valid feed returns no usable items
- **THEN** its health is a warning, not a hard failure.

#### Scenario: Successful fetch
- **WHEN** a source returns a parseable feed with items
- **THEN** its health is healthy with current fetch time and item count.

### Requirement: Fetch run reporting

The system SHALL record one report per ingestion run with start/finish time, duration, source totals, successes/failures, items seen/new/updated/converted/deferred, errors, and optional AI/token counters; a manual fetch SHALL print the summary and support limiting to named sources while bypassing the schedule gate.

#### Scenario: Completed run
- **WHEN** an ingestion run completes
- **THEN** a fetch-log row and printed summary report the counters and any errors.

#### Scenario: Manual fetch
- **WHEN** an operator runs manual fetch outside an allowed schedule window
- **THEN** it still runs and reports results.

### Requirement: Language handling hand-off

Ingestion SHALL preserve original text and language for every non-edition-language item and hand off to the language pipeline for conversion/translation; it SHALL NOT present untranslated text as translated or drop stories solely because translation is pending.

#### Scenario: Non-edition language item
- **WHEN** an item's language differs from the edition language
- **THEN** original text and language are retained and translation state is recorded for the worker.
