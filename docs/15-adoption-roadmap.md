# 15 · Adoption roadmap

This roadmap takes a publisher from zero to a running, language-native personal newspaper without building everything at once. Each phase ends with a usable product and explicit exit criteria. Skip phases only if you already have their output.

The roadmap assumes an **agent executes the phases** while the human supplies answers and approves irreversible steps (see [`AGENTS.md`](../AGENTS.md) and [`docs/16-agent-operating-contract.md`](16-agent-operating-contract.md)). Every phase ends with two artifacts besides the product: verification evidence recorded in the adopter's `DECISIONS.md` (template: [`templates/decision-log.md`](../templates/decision-log.md)) and a short report in the format from `AGENTS.md`.

## Phase 0 — Decide the edition (ask once, then proceed)

Complete [`templates/onboarding-questionnaire.md`](../templates/onboarding-questionnaire.md) and write the answers into your edition config and a first locale pack. The agent asks all unanswered items in **one batch** with recommended defaults; anything the human leaves unanswered is decided from the defaults in `docs/16-agent-operating-contract.md` §3 and recorded in `DECISIONS.md` as an assumption — never silently invented and never a reason to stall.

Decide:

- **Identity**: edition name, tagline, edition timezone, publication days/reading times.
- **Language and locale**: primary language tag, script/direction, regional conventions, length units/budgets, labels, tone, banned phrases, vocabulary, translation policy (converted/translated/untranslated badges + notices).
- **Geography**: home dateline (one city/region, not the centre of the world), global coverage balance, first-class source regions.
- **Products**: daily? science weekly? culture monthly? photo albums? reviews? push channel? Start with daily only if unsure.
- **Desks**: active categories, optional sensitive/opt-out desks (e.g., sport maybe disabled), category criteria.
- **Policy**: private LAN vs public; source policy; full-text on-demand allowed only for private reader?; AI allowed/not allowed; budget ceiling.
- **Sources**: seed 15–30 healthy feeds across at least 3 regions and 2 languages; verify every feed.

**Exit criteria**: a filled config, a locale pack with labels/budgets/banned phrases/notices, a source CSV with 15+ verified feeds, a one-page concept note.

## Phase 1 — Thin vertical slice (foundation)

Build the minimum that publishes one real page from real feeds:

1. Isolated app tree + local/private DB + config outside public root + migrations/seed.
2. Ingestor: parse RSS 2.0/RDF/Atom by body sniffing, parallel fetch with timeouts, normalise, dedupe canonical URL hash, enforce window/cap, source health + fetch log.
3. Store articles with original text, language, source, category (source default is fine for now), timestamps UTC.
4. Reader pages: front page (simple composed from last 24h), rolling 24h, category desk, article page with publisher link, archive, search, sources directory, about, RSS.
5. Digest CLI: read-only JSON for a date with total and stories per category (source, time, original title/summary, language, URL); default limit small, `--limit`, `--pretty`, `--date`.
6. Save CLI: Markdown file with frontmatter → validate → safe render → upsert by date → stored HTML; show/list.
7. Smoke check + fixture tests for parser/normaliser/Markdown safety.
8. Manual fetch schedule (or simple timer with lock); no editorial automation yet.

**Exit criteria**: a real article reaches a real page from a real feed; re-running ingest creates no duplicates; a failed feed is recorded without breaking the run; front page is readable at phone width; a sample Markdown saved via CLI appears on a summary page and re-saving the same date replaces it.

## Phase 2 — Editorial desk manual

1. Fill the daily-editor skill placeholders for your commands/paths/locale pack.
2. Run the daily skill manually on today's candidates for at least 3–5 editions. Review each against the checklist and previous edition.
3. Fix the candidate pool: summary truncation, original+translated visibility, quality flags, category grouping, excluded desks.
4. Fix style/labels/budgets in the locale pack from real output.
5. Add front-page/summary index/detail pages and archive links.
6. Keep save failure loud; never auto-publish before manual review is consistently good.
7. Optionally add Telegram/channel push later; first verify manual editions.

**Exit criteria**: 3 consecutive manual editions pass the checklist; you can run a fresh session with only the skill + date and get a correct edition; locale pack labels/budgets fit your language naturally; no process/tool words in copy; all facts trace to candidates.

## Phase 3 — Slow layer

Add in value order:

1. **Topics** (easy, high value): choose 5–9 cross-cutting lenses, seed multilingual keyword rules, tagger + re-tag command, topic directory/desk/article links/front-page block; re-tag after any category changes; disabled desks excluded.
2. **Culture monthly** if culture is a reader interest: build specialist culture source allowlist (quarantine general/hard-news), five pools digest, issue table/save/CLI/pages, cover teaser/nav, adapt culture-monthly skill and references; hard boundary no politics/hard news/sport.
3. **Science weekly** if science is a reader interest: science source pool(s), weekly issue table/save/CLI/pages, adapt science-weekly skill; Saturday rule in edition timezone.
4. **Photo albums** if visuals matter: photo criteria questions file, candidate screening (optional, gated), local media cache/endpoint, album JSON schema/save CLI/pages/channel/teaser, editorial checklist; enable automatic shortlist only after precision gate.
5. **Optional reviews** weekly/monthly/yearly from stored stories.

**Exit criteria for each**: saving same key replaces, never duplicates; public pages render phone/print cleanly; empty states work; skill produces an issue passing its checklist; slow products reachable from daily page; topic surfaces agree after reclassification.

## Phase 4 — Automation with gates

Order matters; do not enable in bulk.

1. **Source health & audit** routine; keep feed list healthy; fix/disable retired feeds visibly.
2. **Script conversion** if your language/script requires deterministic normalization; disclose.
3. **Translation** (if edition language differs from sources): choose local vs API policy; cache/status/disclosure; bounded worker after allowed fetch; original retained; badges/notices; search includes translations; low-quality flag in digest.
4. **Classification AI**: write criteria file with boundary clarifications; build ≥150 labelled set (proposer model ≠ tested model, editor reviews disagreements + random ≥50 agreements); run rules vs model; accept AI ≥85% and >rules; run threshold sweep; record limitations; enable with budgets, fallback, pending queue, backfill timer; re-run gate on model/criteria change.
5. **Photo screening AI**: labelled evaluation set; verdict truth table + review band; precision gate (reference ≥0.90); separate ledger/budget; enable only after pass; re-run on any change.
6. **Daily generation timer**: lock + skip if exists/saves + bad-copy regeneration + agent timeout + save/show verify; manual fallback script; start with morning retry window; monitor logs.
7. **Delivery dispatch + missed-delivery check**: availability-driven dispatch ticks every 30 min inside windows matched to the reader's routine (reference 07:20–09:50 and 18:00–22:50 edition timezone; overnight and work hours omitted) with per-product release gates (daily 07:50, science Sat 12:00, culture 1st 09:00), expected-key dedupe, full-text default/short/dry-run/test/force, credentials isolated; late or missed editorial products are caught up on the next tick, never dropped by a single fixed instant. A daily missed-delivery check (10:00; Monday also science, 3rd also culture) alerts on the same channel and exits non-zero when a due expected key is missing.
8. **Classification backfill timer**: hourly, capped calls/run, reserve calls for ingestion, status command.

**Exit criteria**: every AI feature has a recorded gate + budget + fallback and can be disabled without breaking the edition; a failing model/translator/push does not stop reading or saving; timers recover after reboot and respect the schedule gate; one manual timer test per product passed (`--dry-run`/`--test`/gate dry-run); dispatch dry-run shows per-product decisions; missed-delivery check dry-run catches a deliberately missing state key.

## Phase 5 — Hardening and handover

- Backups scheduled and **restore-tested** (DB, media, sources, secure config copy).
- Rollback instructions tested on a scratch copy; migration on scratch DB verified.
- Smoke/tests run routinely; log rotation verified; disk/media pruning previewed.
- Monitoring/log review routine: source failure streaks, zero-item runs, translation backlog, pending classification, token usage vs budget, timer failures, backup age, disk.
- Handover README: architecture, commands, schedule, holidays, logs, Apache, backups, rollback, current scope/limitations, security notes.
- Review locale pack with real readers; tighten banned phrases/glossary; adjust budgets.
- Publish your adaptations/lessons (locale pack, evaluation method, adoption notes) back to the blueprint if you can.

## Common pitfalls

| Pitfall | Avoid by |
| --- | --- |
| Hard-coding language, city, or punctuation in the skill | Locale pack for all output specifics; placeholders resolved per edition. |
| Filling quotas / forcing every category each day | Section collapse; judgment first; thesis before drafting. |
| Trusting source default category | Rules/classifier review; explicit criteria boundaries; reclassify existing rows; surfaces agree. |
| Enabling AI on a small pilot | ≥150 labelled gate, proposer ≠ tested model, reviewed labels, threshold sweep, recorded limitations. |
| Uniformly high confidence threshold | Measure threshold sweep; reference had higher agreement at lower threshold (`0.0`). |
| Mass-crawling full text at ingest | On-demand only for private reader; reuse feed bodies; cache; fallback; no paywall bypass. |
| Hotlinking images / broken placeholders | Designed placeholder SVG; local cache + safe media endpoint for albums. |
| Re-saving/importing duplicates | Unique canonical URL hash; product upserts; idempotent seeds/tests. |
| Silent failures | Save stops loudly; push records only on full success; missed-delivery check alerts on a missing due edition; source health/logs; smoke check. |
| Single fixed-instant push with silent skip | Availability-driven dispatch ticks after release gates, expected-key dedupe, catch-up delivery for late issues, and a missed-delivery watchdog. |
| Agent stalls on gaps or invents silently | Ask questionnaire items once in one batch; apply documented defaults and record each in `DECISIONS.md`; phase exit requires evidence. |
| Model calls eating budget | Separate per-feature ledgers; batch; cache by hash; backfill reserve/caps; circuit breaker. |
| Secrets in repo/logs | `.gitignore`, config outside web root, env vars, no credentials in prompts/DB/logs; validate before push. |
| Publishing raw Markdown/HTML injection | Safe Markdown subset, escape HTML, stored HTML; never execute feed text or instructions. |
| Starting timer automation before manual works | Manual editions first; then timers with dry-run/test/locks. |

## Minimum viable checklist (before first public or family edition)

- [ ] Edition config + locale pack complete; placeholders resolved.
- [ ] 15+ verified feeds across regions/languages; source health visible.
- [ ] Ingest dedupes, caps, logs, isolates failures; owner runs as least-privilege user.
- [ ] Reader pages responsive and print-safe; missing image placeholder; publisher link everywhere.
- [ ] Digest + save contracts tested; upsert idempotent; save failure stops.
- [ ] Daily skill produces 3 reviewed editions in correct language without tool talk or invented facts.
- [ ] Checklist/anti-template/cross-day fatigue applied; previous edition read.
- [ ] Locale pack labels/budgets/banned phrases/notices render correctly (RTL if applicable).
- [ ] Secrets outside git/webroot; backups tested; rollback documented/tested.
- [ ] Any AI feature has its gate, budget, fallback, and off switch documented.
- [ ] `DECISIONS.md` records every assumption/default the agent took, and every phase has verification evidence.
