# Original system snapshot

A compact description of the reference implementation's stack and decisions, for adopters comparing their own architecture. It is **not a requirement**; see [`docs/02-system-architecture.md`](../docs/02-system-architecture.md) §6 for the portable takeaway next to each choice.

## Host and stack

- Raspberry Pi 5 (8 GB, 4 cores), home LAN, private single-reader site.
- Apache 2.4 with `mod_php` 8.4, `AllowOverride None`, no `mod_rewrite`; PHP pages in `public/` served through a dedicated `Alias /newsreport`.
- MariaDB 11.8, `utf8mb4`, InnoDB, UTC datetimes, ordered SQL migrations ledger, seeded categories/sources/settings/topics.
- Systemd oneshot services + timers; `flock` locks; logrotate.
- Python virtualenv (`--system-site-packages`) for trafilatura/holidays/ctranslate2/sentencepiece; local Argos models outside webroot.
- No Composer/build step; hand-written minimal app layer and templates.

## Isolation and security

- Only `public/` web-reachable; `app/`, `config/`, `bin/`, `db/`, `storage/`, `models/`, `.venv/` outside public.
- Dedicated Apache site fragment + guard fragment denying physical app tree even if site fragment disabled.
- Site fragment private-network-only `Require ip` allow list; no port forwarding/tunnel.
- DB user localhost-only; wildcard account removed; credentials outside git in config file; API key in external `.env`; bot credentials in separate project `.env` read-only.
- Generic service-unavailable page on missing config/DB; errors private log.

## Content and feature map

| Area | Reference implementation choice |
| --- | --- |
| Feed parsing | Body sniffing RSS 2.0/RDF/Atom; `curl_multi` parallel fetch with timeouts; canonical URL SHA-1 `url_hash` unique; import window + per-feed cap; source health + fetch logs. |
| Reader | Server-rendered PHP pages: `index`, `rolling`, `category`, `article`, `archive`, `search`, `topics/topic`, `summaries/summary`, `science/science-issue`, `life/life-issue`, `photos/photo`, `sources`, `about`, `rss`, freshness JSON. |
| Design | Broadsheet paper/ink/red palette, serif body/sans labels system stack, masthead/ticker/lead/rail/footer, fixed image aspect ratios, designed SVG placeholder, print styles, mobile no-overflow, reduced-motion ticker. |
| Full text (private) | On demand first open; reuse feed body ≥1800 chars; PHP fetch HTML → Python trafilatura primary + bs4/lxml fallback; plain text cache; status ok/empty/blocked/failed; per-article lock; retry; search joins body; no paywall bypass. |
| Translation | OpenCC batch simplified→traditional + glossary; Argos offline via CTranslate2: en→zt, ja→en→zt warned two-hop; per-field `translations` cache; worker after allowed fetch (`--titles --limit=100 --time=420`); on-demand body translation; translated search; badges/notices. |
| Classification | Decision model `choice` (`jev-1.13-free`, switchable) on title+summary ≤500 chars; keyword rules fallback (zh-Hant/zh-Hans/en/ja weighted, deterministic priority); source default last; metadata/input hash/pending; per-feature call ledger budgets/breaker; throttled backfill timer with reserve; 160-row evaluation gate; `ai-eval.php` sample/propose/run tooling. |
| Topics | 9 seeded topics; `topic_rules` keywords; `bin/tag.php` rebuild; Latin word-boundary vs non-Latin substring; surfaces directory/desk/front block/article links; disabled category/source exclusion. |
| Editorial products | `editorial_summaries` (daily), `science_weekly` (Saturday), `life_monthly` (completed month) keyed by date/date/month; Markdown source + stored HTML; custom safe Markdown renderer; CLI digest + save + show/list; indexes/detail pages; related candidate list on culture issues. |
| Photo desk | `photo_candidates` with typed 6-question JSON answers + cache key; `photo_selection_calls` separate ledger; GD download/orient/flatten/resize/JPEG content-addressed cache; deterministic verdict thresholds 0.70/0.70/2.50/2.00, distressing 0.50, margins 0.10/0.25; precision gate; `photo-albums.php` collect/candidates/explain/evaluate/save/list/show/delete; album JSON schema strict; `photos`/`photo`/media endpoint; latest album teaser. |
| Scheduling | systemd timer ticks 06:30/09:00/13:00/18:00/18:50; gate allows weekday non-holiday 06:00–08:29 and 18:00–18:59, weekend/holiday 09:00–18:59; holiday package + JSON override; persistent catch-up; dry-run `--at`. |
| Daily summary automation | User timer 06:50 and 07:20; shell script lock, skip if exists and saves, move bad copy and regenerate; invokes OpenCode CLI `timeout 1200 ... --model ...`; after run saves and shows; manual date argument fallback. |
| Push | Standalone PHP script (`telegram-push.php`) reading Markdown source latest; full text split ≤~3300 chars numbered; first/last link; `--short`/`--test`/`--dry-run`/`--force`/`--base-url`; dedupe state JSON; separate rsshub bot credentials; timers daily 07:50, Saturday 12:00, 1st 09:00. |
| Tests/ops | `tests/run.php` fixtures; `bin/smoke.php` prerequisites/seeds/routes; `bin/audit-feeds.php`; logrotate; backups/rollback docs; README with commands and scope/limitations. |

## Database tables (reference)

`schema_migrations`, `settings`, `categories`, `sources`, `articles`, `fetch_logs`, `article_bodies`, `translations`, `category_rules`, `classification_calls`, `topics`, `topic_rules`, `article_topics`, `editorial_summaries`, `science_weekly`, `life_monthly`, `photo_albums`, `photo_album_items`, `photo_candidates`, `photo_selection_calls` (plus earlier cleanup/backup tables). Full field overview in [`docs/12-data-model-and-specs.md`](../docs/12-data-model-and-specs.md).

## Reference numbers

- Sources: 117 registered, 112 enabled at peak (sport+WHO disabled); later added culture/literature/art feeds to reach 117 from initial 81.
- Eval set: 160 rows (19 scenario + 141 sampled), 112 reviewed by editor, 0 corrections.
- Classification: rules 61.25%, AI r1 90.00%, AI r2 88.75%; `confidence_min = 0.0`; batches 20–40; summary ≤500 chars.
- Photo pilot: 45 images, 31 sources; 9 shortlist, 7 review, 29 rejected; 2/47 downloads 403; ~2,539 input tokens & 0.6 s average request.
- Product budgets: daily 1,600–2,300 chars; science 2,000–2,800; culture 4,500–6,000 (source language).
- Timers: daily summary 06:50/07:20; push 07:50, Sat 12:00, 1st 09:00; classification backfill hourly at :15 capped 3 calls/run reserve 20.
