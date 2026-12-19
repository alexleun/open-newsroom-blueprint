# 12 · Data model, contracts, and spec-driven workflow

This document gives a tech-agnostic relational overview and the editorial automation contracts. The exact SQL is an implementation choice; the invariants and upsert semantics are not.

## 1. Tables / entities

| Entity | Purpose | Key fields / constraints |
| --- | --- | --- |
| `schema_migrations` | Ledger of applied migrations | `version` PK, `applied_at`; re-run is no-op. |
| `settings` | Editable key/value settings with code defaults | `k` PK, `v`; insert missing only on seed. |
| `categories` | Enabled desks/labels/colours/order | `slug` PK, `name_local` (or name fields), `name_en` optional, `color`, `sort_order`, `enabled`. Navigation/desks/filters read registry, not hard-coded lists. |
| `sources` | Publisher registry + health | `id`, `slug` UQ, `name`, `short_name`, `website_url`, `rss_url`, `language`, `default_category` FK, `region`, `weight`, `enabled`, `translate`, `health`, `last_fetch_at`, `last_ok_at`, `last_error`, `last_item_count`, `consecutive_failures`, timestamps. |
| `articles` | Stored stories, one per canonical URL | `id` PK, `source_id` FK, `url`, `url_hash` UNIQUE (canonical URL digest), `title`, `summary`, `title_original`, `summary_original`, `language`, `translation_status`, `category` FK, `published_at`, `fetched_at`, `image_url`, `char_count`, `views`, optional `title_translated`/`summary_translated` or translation join, classification metadata (`category_method`, `category_model`, `category_confidence`, `category_probabilities`, `category_input_hash`, `category_classified_at`, `pending_ai`), timestamps. Indexes on `published_at`, `(category, published_at)`, `(source_id, published_at)`, `(category_method)` etc. |
| `fetch_logs` | One row per ingest run | `id`, `started_at`, `finished_at`, `duration_ms`, `feeds_total`, `feeds_ok`, `feeds_failed`, `items_seen`, `items_new`, `items_updated`, `items_converted`, `items_deferred`, `errors_json`, optional `items_ai_classified`, tokens. |
| `article_bodies` (optional) | On-demand full text or substantial feed body | `article_id` PK/FK, `body_text`, `body_chars`, `source_url`, `extractor` (feed/trafilatura/fallback), `status` (ok/empty/blocked/failed), `error`, `extracted_at`. One row per article. |
| `translations` (optional) | Cached local/remote translations per field | `article_id`, `field` (title/summary/body), `source_language`, `translated_text`, `provider`, `model`, `status`, `error`, `created_at`/`updated_at`; unique key article+field; originals remain on article. |
| `category_rules` (optional) | Inspectable keyword fallback rules | `category`, `keyword`, `weight`; seeded from one file; deterministic tie-break priority configured. |
| `classification_calls` | Classification budget/audit ledger | call/batch timing, model, status, input/output tokens, article count, error; backs per-hour/day limits, backoff, breaker. |
| `topics` | Topic registry | `id`, `slug` UQ, localized names, description, `sort_order`, `enabled`. |
| `topic_rules` | Keyword rules per topic | `topic_id`, `keyword`; re-seeded idempotently (replace rule set). |
| `article_topics` | Multi-label links | `article_id`, `topic_id`; unique pair; rebuilt idempotently by tagger. |
| `editorial_summaries` | Daily edition storage | `summary_date` UNIQUE/upsert key, `title`, `body_markdown`, `body_html`, `source_articles`, `generated_at`, timestamps. |
| `science_weekly` | Science weekly issues | `issue_date` (Saturday) upsert key, `title`, `body_markdown`, `body_html`, `source_articles`, `generated_at`. |
| `life_monthly` / `culture_monthly` | Culture magazine issues | `issue_month` (`YYYY-MM`) upsert key, `title`, `standfirst`, `body_markdown`, `body_html`, `source_articles`, `generated_at`, reporting period. |
| `photo_albums` | Curated albums | `slug` UNIQUE, `title`, `standfirst`, `theme` nullable enabled category slug, `status` draft/published, `published_on`, `cover_position`, `item_count`, timestamps; index `(status, published_on, id)`, `(theme, status, published_on)`. |
| `photo_album_items` | Ordered album items | `album_id`, `position` (1-based; unique album+position), `article_id`, `image_hash` (sha256 cached JPEG), `original_image_url` (internal record only), `caption` non-empty ≤500, `credit` non-empty ≤200; transactionally replaced on re-save. |
| `photo_candidates` | Screening results cache | `article_id`, `image_url`, `url_hash`, `image_hash`, `width`/`height`, `status` scored/failed, `verdict` shortlist/review/rejected, `section`, `answers` JSON, `model`, `question_version`, `content_hash`, `cache_key` UNIQUE, `fail_reason`, `input_tokens`, `latency_ms`, `scored_at`; indexes on `(status, verdict, scored_at)`, `(article_id)`, `(image_hash)`, `(image_url)`. |
| `photo_selection_calls` | Separate photo screening budget ledger | Same pattern as classification ledger, separate limits/breaker. |
| `push_state` (file or table) | Last successfully pushed edition per product | `kind`, `key` (date/month), `sent_at`; not in git. |

## 2. Invariants to preserve regardless of stack

- **Canonical URL uniqueness** per article; dedupe by normalised URL hash, update fields on re-see.
- **Original text retained** for any converted/translated article; display never destroys provenance.
- **UTC storage**, edition timezone presentation/day boundaries/schedules; consistent 24h window.
- **Idempotent seeds** preserve editorial state (`enabled`, health); descriptive fields update, settings insert only if missing.
- **Ordered migrations** recorded in ledger; never edit applied migrations; add numbered additive files.
- **Product upserts** by edition key (date, Saturday date, month, slug) replace rather than duplicate; saving is transactional and validation precedes write.
- **Safe HTML only** — raw HTML/scripts never executed; stored HTML or safe on-demand rendering only; website never serves raw Markdown.
- **Secrets outside DB/logs/pages/git**; DB user restricted localhost/private network and application DB only.
- **Soft-disable** categories/sources (`enabled=0`) so hiding a desk is reversible and rows stay.
- **Locks** for ingest, editorial generation, photo collection, saves; no overlapping runs.
- **Cached AI/translation** keyed over inputs/model/criteria/version; unchanged inputs make zero calls and stable outputs.
- **Attribution everywhere** — cards, rail, archive, search, RSS, article, albums name publisher and link original.

## 3. Editorial skill contract (recap)

Skills depend on two CLI contracts (full JSON example and command signatures in [`02-system-architecture.md`](02-system-architecture.md) §4):

1. **Digest**: read-only JSON for an edition key: date/month, timezone, total eligible candidate count, groups/categories/pools each with stories including source, time, original title/summary (when available), optional translated fields, language, translation quality, URL. Default limit small; editorial run uses wider limit. Excludes disabled desks. Must not mutate or leak secrets.
2. **Save**: validate + render safe HTML + upsert by edition key + print path/URL on success, exit non-zero and write nothing on failure; never calls AI. Show/list mode verifies readable output.

Skills are written in English but require output in the configured edition language/locale pack and include placeholder anchors (`{{EDITION_NAME}}`, `{{PRIMARY_LANGUAGE}}`, `{{LOCALE_PACK}}`, `{{HOME_DATELINE}}`, `{{TIMEZONE}}`, `{{CANDIDATE_LIMIT}}`, `{{DIGEST_COMMAND}}`, `{{SAVE_COMMAND}}`, `{{SHOW_COMMAND}}`, `{{WORK_DIR}}`, `{{OUTPUT_PATH}}`, `{{OPT_OUT_DESKS}}`, localized label placeholders). A fork binds these; if a value is missing, ask — never silently default to English or another region.

## 4. Spec-driven delivery

The reference project used OpenSpec-style planning for every capability. Distilled workflow:

1. **Proposal** — why this capability, what changes, new/modified capabilities, impact (DB, app, config, operations, external dependencies), out of scope.
2. **Capability specs** — requirements written as testable statements (`The system SHALL …`) each with at least one `WHEN … THEN …` scenario. Keep specs in `specs/` or an `openspec/specs/` tree; update the main spec when a change is archived.
3. **Design** — context/constraints discovered from the real host, goals/non-goals, decisions with alternatives considered and rejected, data model, request/scoring details, failure handling, migration plan, risks/trade-offs. Capture real surprises (e.g., valid RDF served as `text/html`, model confidence not calibrated for filtering).
4. **Tasks** — ordered implementation checklist; mark complete only when behaviour is fully implemented, not partially.
5. **Evaluation artifacts** — labelled CSV, run JSON/Markdown reports, confusion matrix, threshold sweep, token/latency, limitations; stored beside the change, not in production DB.
6. **Verification** — unit/fixture tests (parsing, normalisation, converter, topic matching, classification, Markdown safety, extractor), smoke check (prerequisites, DB, seeds, HTTP 200 routes, tables), feed audit, mobile-width check, print check, backup/rollback check.
7. **Archive** — sync spec deltas into main specs, capture outcomes and lessons.

The distilled capability specs live in [`specs/`](../specs/): platform, ingestion, classification, language, topics, editorial products, reader, photo desk, automation. Use them as a starting checklist for your own implementation and adapt categories/locales/privacy model.

## 5. Reference technology decisions (not requirements)

| Area | Reference choice | Why | Portable takeaway |
| --- | --- | --- | --- |
| Web | Apache Alias `/newsreport` → `public/`, PHP 8.4 no Composer, plain scripts, small partial templates | Host lacked `mod_rewrite`, Composer; minimal dependency surface | Only `public/` served; guard physical app tree; dedicated URL path |
| DB | MariaDB utf8mb4, ordered SQL migrations, no FK constraints in some later tables but app-enforced transactions | Existing host DB | Use transactions/unique constraints; enforce integrity in save |
| Scheduling | systemd user timers/oneshot, `flock`, thirds timezone, holiday gate | Existing host pattern, persistent catch-up, journald | Any scheduler with locks, gate, catch-up, logs |
| Conversion | OpenCC CLI batch by line | Deterministic, fast, no extension | Batch with line-count validation; failure keeps original |
| Translation | Argos offline via CTranslate2, no torch/CUDA, local models | Privacy/no API key on Pi | Local option + cache + disclosure + fallback |
| Extraction | On-demand PHP fetch → Python trafilatura + bs4/lxml fallback | Avoid mass crawl, strongest extraction | On-demand only, plain text cache, fallback summary |
| Search | Escaped `LIKE` over titles/summaries/bodies/translations | MariaDB lacks Chinese ngram parser | Use language-appropriate index; don't blindly FULLTEXT Chinese |
| Classification | Batching decision model `choice` + rules fallback + eval harness | Rules alone misfiled 39% | Gate, audit metadata, budgets, pending queue |
| Photo screening | Decision model typed questions + code verdict + review band | Model answers not verdicts | Deterministic thresholds/margins, separate ledger, precision gate |
| Summary storage | Markdown source + stored HTML in DB; safe custom renderer | Portable backup + fast pages | Keep source portable, render safely, never raw Markdown |
