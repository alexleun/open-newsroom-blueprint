# Language and Localisation Specification

## Purpose

Makes the edition speak the publisher's chosen language/locale while preserving original text, distinguishing script conversion from translation, disclosing machine translation honestly, caching per field, and keeping the edition readable when language services fail.

## Requirements

### Requirement: Locale-driven output

All reader-facing labels, notices, badges, dates, numbers, length budgets, banned phrases, and editorial output SHALL follow the configured locale pack/primary language; nothing in the system SHALL require a particular language or script as default.

#### Scenario: Output language
- **WHEN** an editorial skill whose instructions are English runs with a French locale pack
- **THEN** the published edition and labels are written in French using the pack's budgets and conventions.

#### Scenario: RTL locale
- **WHEN** the locale pack declares right-to-left direction
- **THEN** reader pages render in RTL layout with correct text direction.

### Requirement: Original text retention

The system SHALL retain the original title, summary, body (if stored), source language, and publisher link for every article whose displayed text is converted or translated; conversion/translation SHALL NOT overwrite originals.

#### Scenario: Converted story
- **WHEN** a Simplified Chinese item is converted to Traditional Chinese
- **THEN** the converted display text is stored alongside the original text and marked converted.

#### Scenario: Translated story
- **WHEN** an English item is translated for a Japanese edition
- **THEN** the original English title/summary/language and publisher URL remain stored and accessible.

### Requirement: Script conversion vs translation

Deterministic script conversion SHALL be treated as conversion (not translation), applied in a batch with validation (e.g., line-count match), disclosed with a converted badge/notice, and fall back to original on failure. Translation SHALL be treated as probabilistic, disclosed with a translation notice and, where a pivot language is used, an approximation/multi-hop warning.

#### Scenario: Conversion failure
- **WHEN** a conversion batch fails validation
- **THEN** items keep original text, the failure is recorded, and no converted badge is claimed.

#### Scenario: Two-hop translation
- **WHEN** a source text is translated via an intermediate language
- **THEN** the article page shows the translated badge, machine-translation notice, and multi-hop warning, and retains original access.

### Requirement: Bounded translation worker and cache

Titles and summaries of non-edition-language articles SHALL be translated in bounded batches within a time budget after an allowed fetch/ingest window, newest first, leaving remaining items pending when budget/time is reached. Bodies SHALL be translated on demand (or optionally by bounded worker), never blocking display of originals. Translations SHALL be cached per article/field/source language/provider/model with status and error; unchanged text SHALL NOT be retranslated.

#### Scenario: Batch completes
- **WHEN** the worker runs with time remaining and pending titles
- **THEN** it translates a batch and stores results.

#### Scenario: Time budget reached
- **WHEN** the worker reaches its time limit
- **THEN** it stops cleanly and leaves remaining items pending for the next run.

#### Scenario: Cached translation
- **WHEN** a field already has a successful cached translation
- **THEN** later views use it without rerunning the model.

#### Scenario: On-demand body
- **WHEN** a reader requests body translation
- **THEN** the local/configured model translates and displays it while the original remains available.

### Requirement: Failure handling and retry

A translation failure SHALL be recorded per field without removing originals or blocking ingestion, display, or other translations; failed items SHALL be retryable by a later worker run after a cooldown.

#### Scenario: Model failure
- **WHEN** the translation model fails or returns empty text
- **THEN** the failure is stored and the article keeps its original text and source-language badge.

#### Scenario: Retry later
- **WHEN** a later worker run includes a previously failed item after its retry window
- **THEN** it attempts translation again.

### Requirement: Badges and honest disclosure

The reader UI SHALL show no language badge for native edition-language text; the converted badge for converted script; the translated badge and machine-translation notice for translated text; and the source-language badge plus pending/untranslated notice and original title for items without a successful title/summary translation. It SHALL never show a translated badge/notice implying translation exists when it does not.

#### Scenario: Pending article
- **WHEN** an item has no successful title or summary translation
- **THEN** it shows its source-language badge, original title, and pending notice, not the translated badge.

#### Scenario: Translated article page
- **WHEN** a translated article is opened
- **THEN** the page shows the translated notice, original title, and prominent publisher link.

### Requirement: Translated search

Keyword search SHALL match translated titles, summaries, and bodies in addition to original text; articles without translations SHALL still match through original fields.

#### Scenario: Edition-language query
- **WHEN** a reader searches for a term that appears only in a stored translation
- **THEN** the corresponding article is returned.

#### Scenario: Original-language query
- **WHEN** a reader searches for a term in the untranslated original
- **THEN** the article is still returned.

### Requirement: Glossary and quality flags

The system SHALL support an optional locale glossary applied after conversion/translation and SHALL expose translation quality (`ok|low|none`) with original text in editorial digests so the desk can read the original when quality is low or the language differs.

#### Scenario: Garbled machine output
- **WHEN** a digest includes an item with low-quality translation
- **THEN** the editorial workflow can inspect original title/summary and is instructed not to quote garbled names/numbers or drop the story solely due to translation quality.

### Requirement: Configurable translation policy

Translation SHALL be local-only or use an explicitly configured service per edition policy, with credentials from outside repo/webroot; no text SHALL leave the host without the configured policy allowing it.

#### Scenario: Offline policy
- **WHEN** policy is local/offline and network is unavailable
- **THEN** cached translations remain available and pending items can still be translated by local models; no remote call is made.
