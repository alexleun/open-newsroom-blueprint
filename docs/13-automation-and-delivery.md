# 13 · Automation and delivery

Automation should multiply an editorial routine that already works manually, never replace the first manual run. This document covers scheduled jobs, running the editorial skills non-interactively, budgets, full-text push, tests, and monitoring. An agent implementing this should read it together with [`docs/16-agent-operating-contract.md`](16-agent-operating-contract.md), which records the default schedule/delivery choices when the human has not specified them.

## 1. Jobs and cadence

| Job | Trigger (reference) | Lock | Bounds / guardrails |
| --- | --- | --- | --- |
| Scheduled ingest + enrich | Timer ticks (reference: 5/day — 06:30, 09:00, 13:00, 18:00, 18:50; a denser tick is fine when gated), gate allows weekday morning/evening and weekend/holiday daytime windows | `flock`; overlapping tick exits | Per-feed timeouts, parallel concurrency ~8, wall-clock budget; after allowed fetch also run tagger and bounded translation worker (e.g., `--titles --limit=100 --time=420`). |
| Manual fetch | Operator command | same lock | Always bypasses schedule gate; prints summary; non-zero only if run cannot start. |
| Daily edition generation | Timer 06:50, retry 07:20 (edition timezone) | daily-summary lock | Skip if edition exists and saves; if existing file fails to save, move aside to `.bad.<ts>` and regenerate; agent timeout (reference 20 min); non-interactive; saves and verifies; manual script accepts date. |
| Science weekly generation | Manual/agent editorial desk (`/science-weekly`) | same pattern | Issue date must be Saturday; no automatic generation required — late issues are still delivered by the dispatch tick. |
| Culture monthly generation | Manual/agent editorial desk (`/life-monthly`), first days for the completed month | same pattern | Issue key `YYYY-MM` of the completed month; never generate the current month mid-month. |
| Delivery dispatch | Dispatch tick every 30 min inside configured windows (reference: 07:20–09:50 and 18:00–22:50 edition timezone), persistent | per-product send lock | For each product: after its release gate (daily 07:50, science Sat 12:00, culture 1st 09:00) and once the expected edition key exists, push only if state key differs; otherwise no-op. Late editions are caught on the next tick. Tick frequency bounds catch-up latency, not notification frequency — dedupe still allows one message per edition. |
| Missed-delivery check | Timer daily 10:00 edition timezone (Monday also checks latest Saturday science; 3rd also checks previous-month culture) | — | Reads push state; any due expected key missing → short plain-text alert on the same channel, logged, exit non-zero; all present → silent exit 0. |
| Classification backfill | Hourly at `:15` | lock/ledger | `--backfill-auto` oldest default rows, cap 3 model calls/run (~120 articles at 40/batch), reserves 20 daily calls for ingestion; stops when daily/hourly budget tight; resumable; failures eligible next run. |
| Photo collection (optional) | Manual/periodic | collect lock | Separate budget ledger; window 48h, per-source cap 3, per-run limit 60; refused cleanly if disabled/no key/budget. |
| Log rotation | Daily/system tool | — | Keep e.g. 14 compressed daily files; dry-run check. |
| Backups | Scheduled/manual | — | DB dump + media cache + editorial sources; verify restore. |

## 2. Schedule gate and catch-up

- Timer ticks can be frequent; the **gate** decides if a tick is allowed using edition timezone weekday/weekend, holiday calendar + local overrides, and configured windows. It logs every skip with reason and exits without fetching.
- Reference windows: weekdays non-holiday allowed in morning and evening windows; weekends and public holidays allowed daytime through evening. Configure around the reader's actual reading time; fetching every 10 minutes all day wastes resources unless the product is live/rolling.
- `Persistent=true` (systemd) or equivalent catch-up: missed run after boot executes only if current time falls inside an allowed window; a weekday-morning catch-up is skipped when outside the window. Use a small randomised delay (`RandomizedDelaySec=30`) to absorb timer jitter; windows wide enough to absorb it.
- Holidays: Python `holidays` package or JSON calendar for current year + local override list (e.g., substitution days). If package unavailable, log warning and use overrides; never crash the gate.
- Test gate without fetching: dry-run with an explicit `--at='YYYY-MM-DD HH:MM'` for weekday morning, weekday evening, weekend, public holiday cases.

## 3. Running editorial skills non-interactively

The reference wraps an agent CLI in a shell script:

1. Lock; compute edition key (`TZ=Asia/Hong_Kong date +%F`) unless date argument supplied.
2. If output file exists: try to save it; if save succeeds, exit (already exists); if save fails, move to `*.bad.<ts>` and regenerate.
3. Build a short prompt: role, skill name to load strictly, date, step list (run digest once to work file; edit per skill; write file with required frontmatter; save with command; reply three lines only; do not ask questions; complete directly).
4. Invoke agent CLI non-interactively with timeout (reference: `timeout 1200 opencode run --auto --archived --model … "$PROMPT"`). Model name is configuration; the editorial skill defines behaviour.
5. After agent exits: verify output file non-empty; run save command; run show/verify; echo success. Fail non-zero on any missing step; do not silently leave stale file.
6. Environment: run as the web/app user so DB/storage permissions stay consistent; logs go to timer journal/log file; locks prevent overlap.
7. Start manual: run generation on demand and inspect output before enabling the timer. Keep manual fallback (`generate-daily-summary.sh YYYY-MM-DD`).

Agent prompt template (generic):

```text
You are the editor-in-chief of {{EDITION_NAME}}. Load and strictly follow the {{SKILL_NAME}} skill to complete the edition for {{EDITION_KEY}}.

Steps:
1. Run the digest command once for {{EDITION_KEY}} with the configured limit and pretty output to {{WORK_DIR}}.
2. Follow the skill's workflow and format: triage, choose the lead, write the edition in {{PRIMARY_LANGUAGE}} using the locale pack {{LOCALE_PACK}}; do not use old templates.
3. Write {{OUTPUT_PATH}}/{{EDITION_KEY}}.md with frontmatter.
4. Save it with the save command and verify.
5. Reply with three lines only: saved path, source article count, one-sentence lead/judgment. Do not paste the full edition.

Do not ask questions; complete the task.
```

## 4. Delivery / push

- One-shot standalone script (no agent session, no conversational bot) parses frontmatter/title/standfirst, builds messages, and delivers a product dictated by an external trigger tick.
- **Availability-driven dispatch, not a single fixed instant**: a periodic dispatcher tick (reference: every 30 min inside windows around the reader's routine — 07:20–09:50 and 18:00–22:50; omit overnight and work hours when the reader cannot open the LAN edition) evaluates each product. Ticks bound catch-up latency, not notification frequency — dedupe still sends at most one message per edition. It computes the expected edition key (daily = today; science = most recent Saturday; culture = previous month), applies a release gate (daily 07:50; science Saturday 12:00; culture 1st 09:00 edition timezone), and sends once only when the expected edition file exists and the recorded state key differs. A missing expected edition is a quiet no-op for that tick; a late issue is delivered on the next tick after it appears; a tick with nothing new is a successful no-op. An explicit `--date`/`--month` request for a missing file fails non-zero before sending.
- **Full text default**: first message = product name, edition title, date, standfirst/quote, edition link; body = full edition with leading `# title` and standfirst removed (already in first message), split at paragraph boundaries under safe channel limit (reference ~3,300 chars for Telegram), each numbered `(i/N)`; final message repeats link. `--short` sends header + excerpt preview. `--base-url` configurable (LAN address changes); default documented, not hard-coded in logic.
- **State**: `var/telegram-push-state.json` (not git) records `{kind: {key, sent_at}}`; a dispatch tick skips same key; `--force` overrides; `--test` sends marked test and never records; `--dry-run` prints decisions/messages, count, URL and sends nothing.
- **Failure semantics**: record pushed only after **every** message accepted; a failed channel request exits non-zero, does not update state, remains eligible next tick, visible in logs/journal. Missing credentials fail before any request. Partial multi-message send means not recorded. A missing expected edition during automatic dispatch is surfaced by the missed-delivery check rather than by exiting non-zero on every tick.
- **Missed-delivery check (dead-man switch)**: a separate daily timer (reference 10:00) verifies the push state has the expected key for products due a final check — daily every day, science on Monday for the latest Saturday, culture on the 3rd for the previous month. On a miss it sends a short plain-text alert through the same bot, logs the miss and exits non-zero; all present exits 0 silently; an alert send failure logs and exits non-zero. This is what makes "edition never generated/published" visible instead of looking like a successful skip.
- **Credential isolation**: read token/chat id from a secret source outside repo/webroot (reference reused another project's `.env` directly, read-only, never copied); do not reuse interactive bot credentials; never log tokens.
- **Timers**: systemd user timers or equivalent with persistent catch-up and linger; timezone set in service environment; test/install/update scripts validate required binaries/env; lock dispatch ticks against overlap; `--test` per product before enabling; `--dry-run` inspect decisions and messages. Installing the new dispatch/check timers must disable and remove the superseded one-shot push timers.

## 5. AI budgets and reliability

For every AI feature (classification, photo screening, optional editorial generation):

- Read key from environment or `.env` outside repo/public root; no keys in DB/logs/errors/git.
- Per-feature ledger (`classification_calls`, `photo_selection_calls`) stores batch timing/status/token usage; budgets read from config (`max_calls_per_hour`, `max_calls_per_day`, `max_items_per_run`, `backfill_reserve_calls`, `backfill_max_calls_per_run`).
- Retry only timeouts/5xx/transient network with bounded backoff (e.g., 2 retries, 2 s base); never immediate retry on 429 or auth errors. On 429 pause all calls for `max(Retry-After, rate_limit_backoff_minutes)`; on 401/402/403 pause for `auth_pause_hours` until operator fixes config. Circuit breaker after N failed batches pauses for cooldown.
- Classification never blocks ingestion beyond timeout; fallback rows marked `pending_ai` and retried by backfill/pending queue. Photo collection refused cleanly if disabled/no key/budget; albums unaffected.
- **Cost control**: batch 20–40 articles; truncate summary (500 chars) and title (300 chars); short criteria; cache by input/model/criteria hash; separate backfill timer capped per run; monitor token/day usage via ledger commands (`--ai-usage`, `--backfill-status`).
- **No full bodies or reader data** sent for classification/photo scoring; translation policy configured (local preferred; remote only explicit).

## 6. Tests, smoke checks, and monitoring

- **Fixture tests**: parser (RSS 2.0/RDF/Atom and wrong Content-Type), normalisation, HTML stripping, script converter, topic matching (word boundaries + substrings), category rule classifier, safe Markdown rendering (HTML escaped, subset only), full-text extractor fallback, summary format/labels.
- **Smoke check** run as app user: required capabilities/modules (DB, HTTP, mbstring, XML, image, converter), DB connectivity, seeded counts, all public routes HTTP 200, expected tables exist. Fails loudly if prerequisites missing — never silently produce corrupted text/empty pages.
- **Feed audit**: reachability and parse result for all enabled feeds before launch and periodically; source health visible in admin/CLI.
- **Cron/timer checks**: list timers, journal tail, dry-run gate cases, manual generation, `--dry-run`/`--test` push, classification usage/backfill status, photo candidate explain/eval.
- **Operational metrics**: fetch logs (duration, counts, failures, conversion/translation deferrals), source health failures, translation coverage/pending/failed, classification method mix (`ai`/`rules`/`default`/pending), photo verdict mix, token/call usage, timer success/failure, disk/cache size, backup age.
- **Alerts** (at least logs checked daily): repeated fetch failures for a source, zero items in a run, translation worker stuck, model auth/budget pause, timer failure/missed generation, push failure, missed-delivery check alert, disk above threshold. Start with operational visibility before dashboards.

## 7. Adding a new capability safely

1. Write/update the capability spec with requirements and scenarios.
2. Design with constraints verified from the real host (do not assume).
3. Prefer additive migration and a feature flag/setting (default off for AI features).
4. Implement behind the flag; add fixtures and a smoke expectation.
5. If AI/model-driven: build labelled set, evaluation gate, record results and limitations before enabling.
6. Manual run + review; then enable timer/flag; keep rollback path.
7. Update docs/spec archive; note outcomes and lessons.
