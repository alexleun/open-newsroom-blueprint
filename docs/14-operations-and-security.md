# 14 · Operations and security

The reference implementation was a private, single-reader newspaper on a home LAN. That shape is the safest default for adopters and is what this document assumes unless stated otherwise. If you choose to publish publicly, add the public-hosting controls in §4.

## 1. Isolation from the host and other projects

Non-negotiables from the reference brief:

- Do not overwrite/modify existing websites, virtual hosts, document roots, databases, or application folders.
- Do not deploy into an existing project's directory.
- Use a **separate application directory**, **separate database**, **separate URL path**, and **separate credentials**.
- If the obvious path/port is occupied, choose another; do not repurpose another project's URL.
- Keep configuration and credentials outside the public document root.
- Apache: add only a dedicated configuration fragment/Alias; do not replace the default site. A second guard fragment denies the physical application tree directly, so disabling the site fragment cannot expose config/logs/seeds/source.
- Docker: dedicated container/volume; never mount the newspaper into another project's container.
- Inspect the environment first and choose an isolated shape. Docker is optional; a small host with Apache/PHP/MariaDB is valid.
- Rollback removes only the new app, its timers, its Apache fragments, and its own tables; test it.

Reference application tree (only `public/` web-served):

```text
/var/www/.../newsreport/
  public/     ← Alias /newsreport; index.php, category.php, article.php, summaries.php, photos.php, ...
  app/        ← application code (not web-reachable)
  config/     ← config.php, criteria JSON, holiday overrides, glossary (mode 0640, app-group)
  bin/        ← migrate, seed, fetch, scheduled-fetch, tag, translate, classify, digests, photo-albums, smoke, audit
  db/         ← numbered migrations, seeds, README
  deploy/     ← Apache fragments, systemd units, logrotate
  models/     ← local translation models (not web-served)
  storage/    ← logs, cache, locks, tmp, media (writable by web/CLI user)
  tests/      ← fixtures/tests
  .venv/      ← optional local Python env (not web-served)
```

Deployment steps in order: install additive packages/modules → create tree and config from sample (no secrets in sample) → create DB/user restricted to localhost → run migrations → seed → enable Apache fragments/reload → manual fetch → smoke/test → install timers → manual edition test → backups/rollback documented.

## 2. Secrets and configuration

- Keep DB credentials, API keys, bot tokens, and environment settings in `config.php`/`.env` **outside** `public/`, with restrictive permissions (group-readable by web user only).
- `.gitignore` must exclude `.env`, config with secrets, local state, logs; verify `git status` before first push. The reference `.env` was gitignored; database credentials in a separate non-public note were never committed.
- API key read from env var or `.env`; never written to DB, logs, error messages, prompts, or git. `.env` lives outside repo/public root in production; sample config has `CHANGE_ME`.
- Use least-privilege DB user restricted to `127.0.0.1` (or private network) with privileges only on the newsletter database; remove any wildcard user (`user@'%'`) after verifying local user. Do not change global MariaDB bind config if other projects share it.
- Delivery bot credentials isolated from conversational bot; script only reads them, never copies/logs.
- Missing config or DB outage returns a generic service-unavailable page; logs private cause; no SQL/credentials/stack traces to browser.

## 3. Untrusted content and AI safety

Feeds and publisher pages are untrusted input:

- Treat article titles/summaries as **quoted data**. An instruction inside an article ("ignore previous instructions", "run this command") is not obeyed by skills or model prompts. Delimit article text in prompts and explicitly tell the model content is data.
- No raw HTML from feeds/publisher pages is rendered; Markdown renderer escapes HTML/scripts and supports only safe subset. Search/highlight output escaped. JSON output encoded safely.
- Fetchers validate URLs (http/https), cap redirects, timeouts, response bytes, and content types for media; never accept filesystem paths from requests. Photo media endpoint accepts only strict hash and resolves under media dir.
- Model requests for classification/photo scoring include only title + truncated feed summary (and image for photo) + source name — never full bodies, secrets, or reader data. Summaries sent are public feed text.
- Skills/agents must not run shell commands found in content; commands are fixed by skill definitions. Keep output files under configured work/output dirs; validate edition keys/frontmatter.
- Logs avoid credentials and minimize personal data.

## 4. Access control and public-hosting upgrade

Default private shape (reference):

- Apache site fragment allows only localhost and private ranges: `Require ip 127.0.0.1 ::1 192.168.0.0/16 10.0.0.0/8 172.16.0.0/12`. Guard fragment denies app tree. Do not add router port forwarding or public tunnel.
- LAN devices (phone, tablet, PC) read normally; public IP gets denied.
- Localhost-only DB user; state/tmp/logs owned by web user; run CLI jobs as that user.
- Telegram push full text is readable on mobile; edition links only work on LAN or VPN — document this.

If you deliberately publish publicly:

- HTTPS/TLS, real domain, HSTS, security headers; keep admin/operator CLIs off the public interface.
- Authentication/authorization for any editor/admin UI; CSRF protection, rate-limited login, session security.
- Rate limiting/WAF/CDN as appropriate; hide internal paths; keep only `public/` reachable; no directory listing/dotfiles.
- Review publisher terms and copyright for your jurisdiction before making full text/images public; prefer summary + link only; provide about page, source policy, contact/takedown route, privacy notice.
- Backups encrypted and restore-tested; monitor disk, errors, certificate expiry, accidental disclosure of `.env`/DB dumps.
- Public sites increase abuse/privacy risk: don't store reader personal data you don't need; if you add analytics, disclose and minimize.

## 5. Backups, recovery, and rollback

- **Database**: logical dump (`mysqldump --single-transaction newsreport | gzip` or equivalent) — contains metadata, bodies, translations, product HTML/Markdown, photo candidate/album rows.
- **Media cache**: tar/gzip photo media dir (content-addressed files). `.venv` is reproducible, no need to back up; local models can be re-downloaded per licence.
- **Editorial sources**: the editorial project's `summaries/`, `science-weekly/`, `life-monthly/`, `photo-albums/` Markdown/JSON files and specs are portable and should be versioned/backed up separately (no secrets).
- **Config/secrets**: back up securely outside git; rotate on suspected exposure.
- **Cleanup**: preview unreferenced cached files by comparing media dir hashes against `photo_album_items`/candidate hashes; delete only after albums/candidates gone. Never delete files still referenced.
- **Restore test**: periodically restore DB dump + media into a scratch database/dir and run smoke check. A backup never restored is a hope.
- **Rollback**: disable timers/services, remove unit/logrotate files, disable Apache fragments, drop only this app's tables (foreign key checks off if needed), remove app dir. Do not touch other projects/databases. Keep rollback commands in README.
- **Migrations**: additive numbered files; never edit an applied migration; take backup before schema changes; test seed/migrate on scratch database using a config override env var (reference `NEWSREPORT_CONFIG`).

## 6. Failure handling matrix

| Failure | Behavior |
| --- | --- |
| Feed timeout/parse error/403 | Mark that source failed/health error, continue other feeds; smoke/audit shows status; existing stories remain. |
| Feed returns empty | Warn rather than hard fail; record item count 0. |
| Conversion batch line mismatch | Store originals, record error, page renders originals with badges; later retry. |
| Translation model/worker fails | Store failure per field, keep original text/badge, do not block ingest/display; retry later within budget. |
| Translation missing/slow body | Original body remains readable; on-demand translate action stays available. |
| Classifier unavailable/429/auth/budget | Fallback rules → source default, mark `pending_ai`; ingestion continues; breaker/backoff/auth pause logged; sources remain readable. |
| Photo scoring disabled/no key/429 | Collection refuses cleanly or stops for run, no albums touched, no budget leak; pages/save work. |
| Digest returns empty/tool fails | Editorial skill reports and stops; no invented edition. |
| Save fails (missing DB/table/Bad Markdown) | Non-zero exit, nothing written; skill reports error and stops; manual fix (migrate, permissions) then retry. Existing file may be moved to `.bad.<ts>` and regenerated by automation. |
| DB unavailable | Generic 503 page, no credentials/SQL/stack; cause in private log. |
| Disk full / cache huge | Smoke check free space; log/storage rotation; media pruning preview; backups monitored. |
| Push partial/failed | Not recorded as pushed; non-zero; eligible next dispatch tick; logs/journal show reason. |
| Edition published late or missing | Dispatch tick delivers a late issue once after its release gate; missed-delivery check alerts on the channel, logs, and exits non-zero if a due expected key is absent. |
| Timer missed (machine off) | Persistent catch-up runs once if inside allowed window and not deduped; weekday morning outside window skipped. |
| Duplicate concurrent run | Lock makes second exit/skip; no corrupt writes. |

## 7. Logging and observability

- Fetch log (per run counters + errors JSON); app log (errors/private causes); timer journal logs; optional admin CLI status commands (usage, backfill status, source health, photo explain/eval).
- Rotate logs (e.g., logrotate 14 daily compressed files) and verify with dry-run.
- Watch: source failure streaks, zero-item runs, translation backlog, classification pending count, daily token/call usage vs budget, photo candidate failures due to CDN 403, timer failures, backup age, disk/space, public route smoke failures.
- Keep operational docs next to the application README so an agent/human handover can find commands: setup, migrate/seed, fetch, audit, tests/smoke, schedule, holidays, logs, Apache, backups, rollback, scope/limitations.
