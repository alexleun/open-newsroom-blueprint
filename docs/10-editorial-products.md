# 10 · Editorial products

The system publishes several editorial products from one content store. Each has its own editor, cadence, candidate pool, structure, and archive. **Do not reuse the daily skeleton for a magazine.** All numeric budgets below are reference defaults from the original source language; the locale pack supplies the equivalent for your language, preserving structure and proportions.

## Product matrix

| Product | Edition key | Cadence | Editor skill | Candidate pool | Main output | Public surfaces |
| --- | --- | --- | --- | --- | --- | --- |
| Daily editorial edition | `YYYY-MM-DD` | Daily (reference 06:50/07:20 HKT; push 07:50) | `skills/daily-editor/` | All eligible categories, up to 12 per category requested (default digest 4) | Markdown edition + stored HTML | `/summaries.php`, `/summary.php?date=…`, front-page link, rail, push |
| Science weekly | `YYYY-MM-DD` (Saturday) | Weekly | `skills/science-weekly-editor/` | Science & tech / supplements / humanities & citizen science pools | Markdown issue + HTML | `/science.php`, `/science-issue.php?date=…`, push |
| Culture monthly | `YYYY-MM` (completed month) | Monthly | `skills/culture-monthly-editor/` | Five specialist culture pools | Markdown issue + HTML | `/life.php` (or localized path), `/life-issue.php?month=…`, cover teaser, nav, push |
| Photo albums | slug + date | Ad hoc / weekly | Photo desk workflow + JSON file | Screened shortlist/review candidates + editor override | JSON album + cached local JPEGs + DB | `/photos.php`, `/photo.php?slug=…`, front-page latest teaser |
| Reviews (optional) | period | Weekly/monthly/yearly | Generated from stored stories | Stored stories by period/topic | Stored report | `/review.php?period=…` |
| Push delivery | edition key | Scheduled | Delivery script/timer | Latest stored edition of each product | Channel messages | Starts with edition header/link; full body split; final link |

## 1. Daily editorial edition

- **Role**: editor-in-chief for a global reader whose home is the configured home dateline. Not a rewriting bot; choose what deserves time.
- **Exclusions**: configured opt-out desks (reference excluded sport from digest and every surface). Celebrity private life not in main edition unless tied to power/money/institution.
- **Structure and reference budgets**:
  - frontmatter: `date`, `generated_at` (edition timezone ISO), `source_articles` (digest total), `title` (localized "Editorial edition | date" pattern);
  - standfirst/dek (one sentence, ~40–60 source characters in reference);
  - **Lead** — one, headline within locale budget, body covering facts, turn/controversy, global meaning (reference 250–380 characters; paragraph count/order not fixed);
  - **Must-reads** — 4–6, bold lead-in headline + 60–120 reference characters: fact + consequence/blind spot + judgment;
  - **Leader** — 600–800 reference characters, one argument, 4–6 paragraphs; strongest concession anywhere natural; ends judgment/unresolved question;
  - **Briefs** — 12–22 one-liners (20–40 reference characters), grouped under active category headings: fact + consequence, no cliffhanger;
  - **Trade-offs** — 150–200 reference characters: what was cut, merged, kept despite risk; no tool talk;
  - **Watch list** — 3 concrete items (names, dates, decisions);
  - total reference 1,600–2,300 characters; ceilings not targets; no empty sections.
- **Skeleton roles** are fixed, but localization supplies the actual headings and title format (see `skills/daily-editor/references/format.md`).
- **Workflow**: read previous edition for cross-day fatigue/anti-template → digest once → triage memo → thesis and selection → write → 16-question checklist → save → verify → three-line reply. Details in [`03-editorial-operations.md`](03-editorial-operations.md) and the skill.
- **Automation contract**: if the output file already exists and saves, skip; if existing file fails to save, move aside to a bad copy and regenerate; agent run has timeout; after generation, save and show/verify; never auto-publish without validation. Start manual.

## 2. Science weekly

- **Role**: editor of a Saturday science edition reviewing the past seven days of science and commenting on it, aimed at the same practical, authority-wary reader who wants selection and judgment, not news recaps.
- **Domains** (reference configuration; adapt): traditional science (astronomy, earth, palaeontology, life science, medicine); computer science (AI, large models, cybersecurity, robotics); climate and engineering (climate science, energy, environment, batteries, materials); humanities and social sciences (policy, international relations, society/ethics where tied to science/tech).
- **Exclusions**: opt-out desks (reference: no sport); everyday weather forecasts, full government speeches, summit itineraries are not science unless tied to science/technology/governance.
- **Reference structure and budgets**:
  - frontmatter: `issue_date`, `generated_at`, `source_articles`, `title` (localized "Science Weekly | ≤ short title");
  - one-sentence standfirst/quote (~40–60 source chars);
  - lead (reference 250–380 chars; one headline; or a science-governance angle if material is thin);
  - leader (reference 600–800 chars; one argument; 4–6 paragraphs; varies opening/concession);
  - sections by configured domains, each 1–3 items (reference 60–120 chars each, bold lead-in headline): example headings traditional science; computing & AI; humanities/social science; climate & engineering; data/cybersecurity;
  - trade-offs (150–200 chars): cut, merged, any single-source major finding/risk; no tool talk;
  - next week (3 concrete items);
  - total reference 2,000–2,800 chars; honest thin weeks.
- **Hard rules**: no invention; unverified hedged; scholar views labelled as views; single-source major discovery flagged and not overhyped; one event once; no tool talk; title-only items treated cautiously (reference could list as "to verify", not invented); save failure stops.
- **Workflow**: confirm Saturday issue date in edition timezone (nearest Saturday when backfilling) → digest once (`--date --limit`) → triage (DUP/PR/EMPTY/SINGLE/NOT-SCIENCE) → week thesis and lead → write → self-check numbers/names/opt-outs/single-source/opinion → save/verify → three-line reply.

## 3. Culture monthly magazine

- **Role**: editor of a monthly global culture, literature, art, leisure, entertainment, and anime/light-novel magazine. Not a second news desk and not a local culture page.
- **Scope/pools** (reference; adapt to locale): literature & publishing; art & exhibitions; film & music; anime, manga & light novels; global leisure & live scenes. Light novels/manga are a first-class culture, not an appendix.
- **Hard boundary**: zero government, politics, policy, legislation, elections, officials' speeches, fares, regulation, tenders, immigration, welfare, courts, crime, diplomatic conflict, hard news, or sport. If a work touches policy, write the work, not the policy.
- **Source allowlist**: only specialist culture/leisure/entertainment/anime feeds; exclude government, general hard-news, international hard-news, business, sport feeds even if an item is categorised culture. Prefer specialist feeds over general news. Curated allowlists + keyword conditions form pools instead of new categories (keeping the 10-category site stable). New specialist feeds go to the registry, seeded idempotently, health-checked.
- **Edition key**: most recent **completed** calendar month; issue month `YYYY-MM`; references the reporting period.
- **Reference structure and budgets** (a magazine, not the daily skeleton):
  - frontmatter: `issue_month`, `generated_at`, `source_articles` (candidate total), `title` (localized product | cover title, ~8–20 reference chars), `standfirst` (one sentence, ~50–80 chars, single line);
  - **Editor's note** — one argument, 500–700 reference chars, 3–5 paragraphs;
  - **Cover story** — one work/person/scene, 1,000–1,400 reference chars, concrete scene/work detail/tension/open question;
  - **Sections** — literature & publishing 2–4 items (100–200 chars each); art & exhibitions 2–4 (100–200); film & music 3–5 (100–180); anime & light novels 3–5 (120–200); global leisure & live scenes 2–4 (120–200); each item bold title lead-in + concrete detail + judgment;
  - **List** — 5–8 dated things to read/watch/listen/visit/play (30–60 chars each; dates still valid; expired events not in next month);
  - **Editor's sourcing note** — 150–250 chars: what was chased/dropped, risky/title-only/single-source, genuine source shortages, no tool talk;
  - **Next month** — 3–5 dated items;
  - total reference 4,500–6,000 chars; at least one substantive literature item and one art item unless sourcing note explains real shortage; at least one light-novel/manga/anime-industry item in the anime section;
  - optional editorial note from the reference: the body becomes a magazine-style cover, issue archive, and a grouped "related reports" list at the bottom linking each candidate report to its stored article and publisher (count links to list). The latest issue appears on the front page and nav automatically; issue pages support previous/next month; drafts/not-found behavior 404.
- **Cover tests**: crosses ≥2 ranges; concrete work/person/scene; tension; leaves a next question. Not policy/fares/elections; not home city by default; not single celebrity gossip; not single work review; not netizen-only event.
- **Discipline**: no gossip (private life only if tied to work/labour/money/industry); no PR (product launch/unboxing/promo unless changes price/rights/safety/creative ecosystem); no review of unseen works (only release/adaptation/funding/box office/awards/platform/reported reaction; never "moving/beautiful/must-see"); no single-source cover; title-only only facts title supports and note in sourcing note; anti-template across issues; global culture test; ≥ half items from outside home region (default, configurable).
- **Workflow**: determine completed month in edition timezone → digest once across five pools (`--month --limit`, samples across weeks/sources, summary cap ~260 chars) → triage → month thesis & cover → pull full detail for 6–12 shortlisted only (`--article=ID`; read original where translation weak; blank body doesn't kill) → write magazine → checklist (20+ questions and red flags) → save/verify → three-line reply.

## 4. Photo albums (summary; full method in [`11-photo-desk.md`](11-photo-desk.md))

- One album = one clear subject/visual thread; typically 6–10 photos; never a dump of every image from a source.
- Composed as a JSON file with `slug`, `title`, optional `standfirst`, optional `theme` (enabled category slug or null), `status` (`draft|published`), `published_on` (`YYYY-MM-DD` HK/edition date), optional `cover_position` (1-based default 1), non-empty `items` each with `article_id`, non-empty `caption` (≤500 chars) and mandatory `credit` (≤200 chars). Unknown fields rejected.
- Save CLI validates, caches/prepares images (abort whole save on any failure → previous album unchanged), upserts by slug transactionally, never calls the model, and works when photo AI is disabled. `--list`/`--show` for drafts+published; `--delete=SLUG --yes` for takedown (does not delete articles/shared media); re-save draft to unpublish.
- Public channel: latest published album featured cover, earlier albums grid with cover/title/date/theme/photo count, theme filter (enabled categories only; unknown theme 404; empty state), pagination (e.g., 12/page); drafts hidden from everything including counts. Album page: breadcrumb, title, standfirst, date, theme link, count, cover as 16:9 lead, remaining in two-column grid, caption/credit/related article/publisher links, copyright notice, prev/next album, back link. Front page teaser: latest published album cover/title/standfirst + up to 3 other photos (max 4), links to album/anchors/channel; if no published album (only drafts or none), block omitted; never falls back to unfiltered feed images.
- Images served only through local media endpoint (`?h=<sha256>` pattern; strict hash validation, immutable cache headers, `nosniff`); missing file → designed placeholder with caption/credit still visible; no remote publisher URLs in album HTML.

## 5. Reviews (optional slow products)

Weekly (past seven days), monthly (month's important stories/topics), and yearly (major themes, science, culture, world shifts) editorial reviews are generated from stored stories and saved like other products; not a separate manual CMS. They are optional; if the daily, science, and culture skills already cover your slow layer, add reviews only when the reader asks for them.

## 6. Persistent editorial product storage and safe rendering

For every product (daily, science, culture):

- One row per edition key; saving same key replaces row (upsert) — no duplicates.
- Keep Markdown source (`body_markdown`) and rendered safe HTML (`body_html`), plus title, article count, generated time, issue-specific fields.
- Safe Markdown subset (reference): headings `#`–`####` (leading title `#` may be skipped on detail pages because page header already shows it), blockquote, unordered list, bold/italic/inline code, paragraphs. **No raw HTML, scripts, images, tables, footnotes, nested lists, links in headings, multi-line quote paragraphs**. Unknown/embedded HTML is displayed as text, never executed. A small renderer is enough; no external parser dependency.
- Save validates key format, frontmatter required fields, non-empty body; renders at save time; re-renders safely on demand only when HTML missing; index/detail pages read stored HTML and never expose raw Markdown.
- Index newest first with key, title, excerpt, count; detail page shows title, key, count, generation time, body, adjacent-key links; empty state; print styling.
- Save failure prints error, exits non-zero, writes nothing; skill stops and reports.

## 7. Delivery / push

Editorial products can be delivered to a channel (reference: Telegram Bot API) as a standalone one-shot script, separate from any conversational assistant bot:

- **Dispatch**: persistent dispatch ticks every 30 min inside windows matched to the reader's routine (reference: 07:20–09:50 and 18:00–22:50 HKT; 16 checks/day) check each product's expected edition key against release gates (daily summary 07:50, science weekly Saturday 12:00, culture monthly 1st 09:00) and send once when the edition exists and its key is not yet recorded. Tick frequency bounds catch-up latency, not notification frequency — dedupe sends at most one message per edition. Late editions are caught on the next tick instead of being dropped by a one-shot timer; a tick with nothing new is a no-op. See `docs/13-automation-and-delivery.md` §4.
- **Missed-delivery check**: a separate daily timer (reference 10:00 HKT; Monday also checks the latest Saturday science issue, the 3rd also checks the previous month's culture issue) alerts on the delivery channel, logs, and exits non-zero when a due expected key is missing from push state.
- **Full-text default**: first message has product name, edition title, date, standfirst/quote, and edition link; body follows as numbered plain-text/HTML messages split at paragraph boundaries under the channel's safe size limit (~3,300 chars in reference), final message repeats link. `--short` gives header + excerpt preview only. `--base-url` configurable for changing host/LAN address.
- **Dedupe**: record last successfully pushed edition key per product in a state file (not in git); dispatch skips same key; `--force` re-pushes; `--test` sends marked test without recording; `--dry-run` prints decisions/formatted messages/count/URL and sends nothing.
- **Failure**: record key only after **every** message is accepted by the channel; any API failure exits non-zero and does not update state so the edition remains eligible next tick; missing token/chat id or an explicitly requested edition file fails before sending (automatic dispatch absence is a quiet no-op surfaced by the missed-delivery check); logs go to systemd journal or equivalent.
- **Credential isolation**: bot token/chat id read from outside repo/webroot and never copied/logged; do not reuse interactive bot credentials for automated editions.
