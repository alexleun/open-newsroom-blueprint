# 02 · System architecture

The blueprint is stack-agnostic. The reference implementation used PHP 8.4 + MariaDB + Apache on a Raspberry Pi with systemd timers and a local Python environment for extraction and translation; another adopter could use Django/Postgres, Node/SQLite, or static generation. What must survive a change of stack are the **layers, contracts, invariants, and fallbacks** below.

## 1. End-to-end flow

```text
                         ┌─────────────────────────────┐
                         │        LOCALE PACK          │
                         │ language · labels · budgets │
                         │ dates · notices · glossary  │
                         └──────────────┬──────────────┘
                                        │ configures presentation & editorial output
                                        ▼
 Publisher feeds ──► Ingestor ──► Content store ──► Classifier ──► Topic tagger ──► Digest CLI(s)
 (source registry)   parallel      (original +      (model →        (keyword         (read-only JSON
                     fetch,        display,         keyword →        rules, multi-      candidate pool)
                     dedupe,       hashes,          source)          label)                │
                     health)       UTC)                                                      ▼
                         │              │                                           Editorial skill
                         │              ├──► Translation worker ◄── originals      (daily / science /
                         │              │     (convert / translate / cache /           culture / photo)
                         │              │      disclose; bounded batches)                    │
                         │              │                                                      ▼
                         │              └──► Reader website ◄──────────────────── Markdown / JSON source
                         │                    (fast + slow layers, safe HTML)         (portable, versionable)
                         │                                                                    │
                         └──► Fetch logs / source health / budgets                     Save CLI
                                                                                       (validate, safe-render,
                                                                                        upsert, report URL)
                                                                                              │
                                                                                              ▼
                                                                                     Delivery / push
                                                                                     (full text, dedupe,
                                                                                      test, dry-run)
```

## 2. Components and responsibilities

| Component | Responsibility | Must not do |
| --- | --- | --- |
| **Locale pack** | Supply all reader-facing labels, length budgets, formatting, tone notes, banned phrases, vocabulary, translation notices, badges, and example style. | Hard-code a language, city, or political perspective. |
| **Source registry** | One record per publisher: slug, name, website, feed URL, content language, default desk, region, editorial weight, enabled state, translation flag, health. | Silently drop a failing source; expose disabled sources publicly. |
| **Ingestor / scheduler** | Fetch enabled feeds in parallel, parse RSS/Atom, isolate failures, normalise items, dedupe by canonical URL hash, enforce import window and per-feed cap, store original and display fields, record source health and run logs. Respect schedule gate and locks. | Block on one failing feed; run overlapping fetches; run during disallowed windows. |
| **Content store** | Durable articles, bodies, translations, topics, products, fetch logs, settings, budgets, and migrations. Store UTC; retain originals; make re-runs idempotent. | Store credentials; expose internal data publicly. |
| **Classifier** | Assign each article to the category its subject belongs to, via decision model → keyword rules → source default. Record method, model, confidence, probabilities, content hash, timestamp, pending flag. | Call an external model during ingestion without timeout/fallback; send full bodies; run without evaluation gate. |
| **Topic tagger** | Multi-label cross-cutting topics using multilingual keyword rules; rebuild links idempotently; exclude disabled sources/categories. | Turn tags into a second category hierarchy; create duplicate links. |
| **Language pipeline** | Retain originals; optionally convert script deterministically; machine-translate titles/summaries in bounded batches and bodies on demand; cache per field; disclose status. | Overwrite originals; claim translation that failed; retranslate unchanged text; send text to remote services without explicit policy. |
| **Digest CLIs** | Read-only query returning a compact JSON candidate pool for a date/period: total count, categories or pools, stories with source, time, original and translated fields, language, translation quality, URL. | Make editorial decisions; mutate content; leak secrets. |
| **Editorial skills** | The actual editing: triage, cluster, rank, choose lead, write in configured language, self-check, save, verify, report briefly. | Invent facts; mention tooling in copy; skip checklists; publish when save fails. |
| **Product stores** | Persist each editorial edition keyed by edition key (date, issue date, month, slug), with portable Markdown/JSON source and rendered safe HTML. Upsert on re-save. | Duplicate editions; expose raw Markdown; execute embedded HTML. |
| **Reader website** | Public pages: front page, rolling 24h, category desks, topics, archive, search, article, products, photo channel, sources, about, RSS, freshness endpoint. Responsive, print styles, placeholders, attribution. | Imply official publisher status; serve broken images; overflow on phone widths. |
| **Photo desk** | Optional screening pipeline (image preparation → decision model questions → deterministic verdict → shortlist/review/rejected) and human-curated albums with captions, credits, cached local images. | Auto-shortlist without a precision gate; hotlink album images; strip credit; include graphic content by accident. |
| **Delivery** | Push latest editions in full (split under channel limits) or short preview; dedupe by edition key; test/dry-run/force; record only after all messages accepted. | Rewrite content; share conversational bot credentials; mark failed sends as pushed. |
| **Evaluation harness** | Sample labelled sets, run rules vs model, compute agreement/confusion/threshold sweep, store reports, gate enablement. | Grade a model on labels produced by itself; hide limitations. |

## 3. Data flow in one sentence per stage

1. **Configure**: adopter answers the onboarding questionnaire and writes an edition config plus at least one locale pack.
2. **Ingest**: scheduler gate allows a tick → parallel fetch → parse by body sniffing (RSS 2.0, RSS 1.0/RDF, Atom) → normalise → canonicalise URL → dedupe → apply window/cap → detect language → store original and display text.
3. **Enrich**: optional script conversion → classification (cached by content hash) → topic tagging → bounded translation worker → optional photo scoring (separate budget) → source health and metrics.
4. **Digest**: per-product read-only CLI returns a compact candidate pool for the requested edition key; no writing, no ranking, no selection.
5. **Edit**: an editorial skill (possibly run by an agent on a schedule) reads the whole pool, writes an internal triage memo, applies selection rules, writes the edition in the locale pack's language, runs its checklist, and writes the Markdown/JSON source file.
6. **Save and verify**: save CLI validates frontmatter and body, renders a safe HTML subset, upserts by edition key in one transaction, returns the public URL, and a show/smoke check confirms it is readable.
7. **Deliver**: reader pages serve stored HTML; optional push sends the full edition split into numbered messages, deduped by edition key; archive and search follow automatically.

## 4. Command contracts used by the skills

The skills are deliberately decoupled from implementation. They only assume a small set of CLI contracts. Replace the placeholder commands in each `SKILL.md` with your commands; keep the output shapes stable.

### 4.1 Digest command (read-only)

```bash
{{DIGEST_COMMAND}} --date={{DATE}} --limit={{CANDIDATE_LIMIT}} --pretty > {{WORK_DIR}}/digest-{{DATE}}.json
```

Expected JSON shape (field names may be mapped by your skill adapter, but the information must be present):

```json
{
  "date": "YYYY-MM-DD",
  "timezone": "{{TIMEZONE}}",
  "total": 986,
  "categories": [
    {
      "slug": "international",
      "name": "{{LOCALIZED_CATEGORY_NAME}}",
      "stories": [
        {
          "id": 12345,
          "source": "Publisher short name",
          "source_slug": "publisher-slug",
          "time": "YYYY-MM-DD HH:MM",
          "language": "en",
          "title": "Original title",
          "summary": "Original feed summary (may be truncated or empty)",
          "title_translated": "Optional translated title",
          "summary_translated": "Optional translated summary",
          "translation_quality": "ok | low | none",
          "url": "https://publisher.example/article"
        }
      ]
    }
  ]
}
```

Rules: default `--limit` should stay small (the reference used 4) and an editorial run requests a wider pool (reference used 12 per category). Sport and other disabled desks are excluded. Original title/summary must always be present when available; translated fields are additive. The digest must be cheap to run in a fresh agent session and must not expose secrets.

For the culture monthly, the digest accepts `--month=YYYY-MM --limit=N` and returns five pools rather than categories. For the science weekly, it accepts `--date=YYYY-MM-DD --limit=N` and returns three pools. For photo albums, a candidates command returns scored `shortlist`/`review` candidates with explanations; an optional `--article=ID` mode returns untruncated summary/body for shortlisted items.

### 4.2 Save command (validate + render + upsert)

```bash
{{SAVE_COMMAND}} --file={{OUTPUT_PATH}}/{{EDITION_KEY}}.md
```

Behavior:

- validates the edition key format (date, month, or issue date), frontmatter fields, non-empty body, and safe Markdown subset;
- renders stored HTML (no raw HTML/scripts/event handlers) and keeps the Markdown source;
- upserts by edition key in one transaction (re-saving replaces, never duplicates);
- prints the stored path and public URL on success; exits non-zero with a clear message on failure and writes nothing;
- never calls an AI model (so saving works during model outages).

A companion show/list command lets the skill or a smoke test verify the saved edition renders:

```bash
{{SHOW_COMMAND}} --date={{DATE}}   # or --month / --slug, depending on product
```

### 4.3 Skill placeholder map

Before installing a skill, resolve these placeholders in its `SKILL.md` and references (or bind them in your agent configuration):

| Placeholder | Meaning |
| --- | --- |
| `{{EDITION_NAME}}` | Name of the newspaper as shown to readers. |
| `{{PRIMARY_LANGUAGE}}` / `{{LOCALE_PACK}}` | Target language tag and locale pack path; all output follows it. |
| `{{HOME_DATELINE}}` | The reader's home city/region; one dateline, not default centre. |
| `{{TIMEZONE}}` | Edition timezone used for dates, issue keys, and schedules. |
| `{{CANDIDATE_LIMIT}}` | Stories per category/pool requested by the digest. |
| `{{DIGEST_COMMAND}}`, `{{SAVE_COMMAND}}`, `{{SHOW_COMMAND}}` | Your CLI entry points. |
| `{{WORK_DIR}}`, `{{OUTPUT_PATH}}` | Temporary and editorial source paths (never web-served). |
| `{{OPT_OUT_DESKS}}` | Categories/products excluded by configuration (for example, sport). |
| Label placeholders (`{{LABEL_FRONT_PAGE}}`, …) | Reader-facing section labels supplied by the locale pack. |

## 5. Architectural patterns worth copying

1. **Isolated public surface.** The app root contains `public/` (the only web-served directory), `app/`, `config/`, `bin/`, `storage/`, `db/`, and optional local runtimes/models. A dedicated web-server alias points at `public/`; a guard denies the physical app tree even if the alias is disabled.
2. **Ordered migrations + idempotent seeds.** Every schema change is a numbered migration recorded in a ledger; seeds update descriptive fields and preserve editorial state (`enabled`, health) and insert missing settings only. Never edit an applied migration.
3. **Portable source + rendered HTML.** Editorial products are stored as Markdown/JSON files in the editorial project and mirrored into product tables with both source and safe HTML. The website serves stored HTML and renders on demand only if HTML is missing, always safely.
4. **UTC storage, edition-time display.** All datetimes are stored and compared in UTC; the edition timezone governs day boundaries, edition keys, schedule windows, and displayed times consistently.
5. **Content-hash caching.** Classification stores a hash of title+summary; translation stores per-field status/provider/error; photo scoring stores a cache key over article id, normalised URL, image hash, article content hash, model, and question version. Unchanged inputs make zero model calls and produce stable results.
6. **Per-feature call ledgers.** Each AI feature has its own call log table and budget (max calls per hour/day, retries, backoff, circuit breaker, auth pause). Ingestion classification is protected by reserves; a photo run cannot exhaust classification calls; a backfill runs throttled and resumable.
7. **Schedule gate + lock.** Timers may tick often; a gate decides whether a tick is allowed for the edition timezone, weekday/weekend, holiday calendar, and configured windows. Manual runs bypass the gate. `flock`/locks prevent overlapping runs for ingest, editorial generation, photo collection, and saves.
8. **Deterministic decisions around model outputs.** Models answer typed questions (choice/noul/score); code maps answers to verdicts/categories using configured thresholds, margins, rule weights, and tie-break order. The model's answer is stored, not hidden.
9. **Single source of truth per fact.** Focused tables (`articles`, `article_bodies`, `translations`, `category_rules`, `topics`, `editorial_summaries`, product tables, `photo_*`) keep hot list queries lean and make optional layers additive.
10. **Everything can be turned off.** Disabling a category/source (sport in the reference) hides it from every surface and direct URL while keeping rows so the change is reversible. Disabling AI classification or photo scoring falls back or refuses cleanly without touching published content.

## 6. Reference stack vs portable blueprint

| Concern | Reference choice | Portable requirement |
| --- | --- | --- |
| Runtime | PHP 8.4 + Apache `mod_php`, no Composer | Any server-rendered stack; must escape output and separate public root. |
| Database | MariaDB 11.8 `utf8mb4` InnoDB, PDO | Any relational DB with utf8mb4-equivalent, transactions, unique constraints. |
| Scheduling | systemd timers + oneshot services + flock | cron, systemd, container scheduler, or CI with locks and timezone control. |
| Conversion | OpenCC batch CLI (Simplified → Traditional in reference) | Deterministic script converter for your language pair, or none. |
| Translation | Local Argos models via CTranslate2 (offline) | Local or API translation with cache, disclosure, fallback; policy configured. |
| Extraction | On-demand fetch + trafilatura with bs4/lxml fallback | Same on-demand privacy boundary; never mass-crawl. |
| Full text search | Escaped `LIKE` over Chinese text | DB-native strategy appropriate to language; may add index/bigram. |
| AI classification | Decision model (`choice`) with keyword rules fallback | Model API/local model + deterministic fallback + evaluation gate. |
| Photo screening | Decision model typed questions, deterministic verdict | Same; thresholds from labelled evaluation; review band. |
| Editorial runtime | OpenCode skill via CLI in a locked shell script | Any agent runtime that can load a skill/prompt and run the digest/save contracts. |
| Push | Standalone PHP Bot API script, split full text | Any channel CLI; same dedupe/test/dry-run semantics. |

## 7. Reader information architecture (reference)

| Page | Role |
| --- | --- |
| Front page | Masthead, edition metadata, ticker, lead + side stories, international before home, home desk, business/tech/science, culture/life/entertainment, magazine teaser, topic block, photo-album teaser, right rail, footer. Empty sections collapse. |
| Rolling 24h | Hour-grouped timeline of the last 24 hours with category filter, last-update time, empty state to archive. |
| Category desk | 24h / 7d / all filters, count, pagination. |
| Topics directory + topic desk | Topic descriptions, counts, latest story; all/week/month/year (or week/month/all) filters. |
| Editorial products | Index and single issue/detail for daily summary, science weekly, culture monthly. |
| Photo channel + album | Published albums newest first with theme filter and pagination; album page with cover, captions, credits, related article and publisher links. |
| Reviews | Weekly/monthly/yearly editorial review generated from stored stories (optional). |
| Archive | Month index with per-day counts, day view with previous/next and category filter. |
| Search | Keyword + category + date range; matches titles/summaries/bodies/translations; highlight, count, empty state. |
| Article | Breadcrumb, kicker, headline, summary, byline/source/time, reading time, language badge, topics, hero image with caption/credit, translation notice + original title, body, copyright note, source box with original link, share/related/archive link. |
| Sources directory | Enabled publishers grouped by region with counts, language, default desk, stored count, last update, website and feed links. |
| About | Concept, source policy, language policy, technical note, copyright. |
| RSS + freshness endpoint | Valid feed with publisher attribution; lightweight check for new stories banner. |
| Weather rail (optional) | Cached public weather source for the edition city; collapses quietly on failure. |

## 8. Related documents

- Data model and specs: [`12-data-model-and-specs.md`](12-data-model-and-specs.md), [`../specs/`](../specs/)
- Language layer: [`08-language-and-localization.md`](08-language-and-localization.md)
- Editorial workflow: [`03-editorial-operations.md`](03-editorial-operations.md)
- Adoption order: [`15-adoption-roadmap.md`](15-adoption-roadmap.md)
