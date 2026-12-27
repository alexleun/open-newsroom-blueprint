# 03 · Editorial operations

This document describes how the editorial desk actually runs: who does what, on what cadence, in what order, and what happens when something fails. It is written for a small desk — often one publisher plus one or more AI-backed editorial skills — and it is deliberately explicit so that a fresh session, with no chat memory, can produce a consistent edition.

## 1. Roles

| Role | Held by | Responsibilities |
| --- | --- | --- |
| **Publisher / owner** | Human | Chooses language and locale pack, home dateline, desks, opt-outs, source policy, privacy model, cadence, and which AI features are enabled. Reviews evaluation gates, approves automation, handles publisher/takedown requests, and owns credentials and backups. |
| **Editor-in-chief (daily skill)** | Agent running the daily editorial skill | Reads the full candidate pool, triages, clusters, ranks, chooses the lead, writes the edition in the configured language, self-checks, saves, verifies, and reports briefly. |
| **Desk editors (product skills)** | Agent running the science weekly / culture monthly / photo desk skills | Produce slower products under their own scope and structure; never reuse the daily skeleton for a magazine. |
| **Human reviewer (optional but recommended at launch)** | Publisher or delegated editor | Approves the first editions, reviews labels for AI evaluation, edits locale-pack style, and audits spot checks before auto-publish is trusted. |
| **System services** | Ingestion, classifier, translator, tagger, scheduler, save CLI, push | Fetch and prepare material, track source health, cache and budget AI calls, render safely, upsert products, deliver. They never write editorial judgment or invent content. |

The editorial skill is **not a rewriting robot**. Its job is to decide what deserves the reader's time, why, and what it means — then say it clearly in the edition's own language.

## 2. Cadence and edition keys

All cadence is anchored to the **edition timezone** configured for the paper, not to the server's local time or UTC display.

| Product | Edition key | Default trigger | Notes |
| --- | --- | --- | --- |
| Daily editorial edition | `YYYY-MM-DD` (edition date) | Each morning or evening (reference: generated 06:50 / retried 07:20; release gate 07:50, then dispatch ticks) | Candidate pool covers the editions since the previous cutoff; digest returns all eligible categories. |
| Science weekly | `YYYY-MM-DD` of a Saturday | Weekly, Saturday (reference: release gate 12:00, then dispatch ticks; late issues still delivered) | If triggered on another day, choose the nearest Saturday per skill rule. |
| Culture monthly | `YYYY-MM` of the most recent **completed** month | Monthly, first week of the following month (reference: issue for 2026-11 generated mid-December; release gate 1st 09:00, then dispatch ticks) | Do not produce the current month mid-month. |
| Photo album | slug, plus `published_on` date | Ad hoc / weekly | Albums are curated from screened candidates; drafts are hidden until published. |
| Classification backfill | n/a | Hourly timer, throttled | Drains historical fallback rows in small batches with a reserved call budget. |
| Periodic reviews | period key | Optional weekly/monthly/yearly | Generated from stored stories, not a separate manual CMS. |

**Fresh-session rule:** a new editorial run must be self-contained. It loads the skill, gets the date from the system command in the edition timezone, runs the digest once, writes to a known path, and saves with the CLI. It must not depend on chat history, a long pasted prompt, or manual SQL.

## 3. Daily editorial workflow

### Step 0 — Open the edition

- Confirm the edition date and current time in the edition timezone using the configured `TZ` (for example `TZ={{TIMEZONE}} date +"%Y-%m-%dT%H:%M:%S%z"`).
- If backfilling an older date, use that date's edition key and digest date.
- Read the **previous edition** (yesterday's lead, leader, and watch list) if one exists. You need it for cross-day fatigue and anti-template checks. Never reuse yesterday's thesis.

### Step 1 — Pull candidates once

Run the digest command **once** for the edition date with the configured candidate limit and pretty JSON. The result is a candidate pool, not a layout.

- Every story may have original title/summary, optional translated title/summary, language, translation quality (`ok`/`low`/`none`), source, time, and URL.
- Original text is authoritative. If `translation_quality` is `low`, or the language is not the edition language, read the original where readable; do not kill a story merely because the machine translation is bad. Rewrite from the original in the edition language.
- Some summaries are empty, image-only, or truncated. Handle them in triage; never fill the gap from memory.
- Total pool is typically tens to hundreds of items. Read all of it before choosing anything.

### Step 2 — Triage in an internal memo (not published)

Mark each candidate before judging:

- **DUP** — same event across sources; merge into one cluster.
- **OPT-OUT / SPORT** — a desk the config excludes; kill (the reference excludes sport; other editions may exclude other desks or none).
- **EMPTY** — summary blank or only an image URL; title-only facts allowed, no background added.
- **GARBLED** — translation/name/place errors; check the original. If original is readable, rewrite from it; otherwise demote or drop.
- **PR** — product launch, promotion, sponsored content; skip unless it changes price, access/rights, safety, or public welfare.
- **OPINION** — commentary, podcast, op-ed, reader letter; background only, not news.
- **SINGLE** — single-source item; usable with hedging, never the lead.
- **TITLE-ONLY** — only title available; write only what the title supports and disclose in trade-offs if material.

Clustering rules: one event = one entry; keep the most detailed/most authoritative/most recent source; conflicting numbers are juxtaposed or omitted, never averaged or silently reconciled.

### Step 3 — Judge and select

- Score each surviving cluster on four dimensions (0–3 each): **reach**, **consequence**, **irreversibility**, **global significance**. Details in [`04-selection-and-judgment.md`](04-selection-and-judgment.md) and `skills/daily-editor/references/selection.md`.
- Write one sentence: **"Today's judgment is …"**. The edition must have one centre. If you cannot write it, change the lead.
- Choose: **1 lead**, **4–6 must-reads**, **12–22 briefs**, a **trade-offs note**, **3 things to watch**. (Numeric ranges are reference defaults; the locale pack or edition config may resize them, but preserve the structure and proportions.)
- Global test for every major item: which people, which money/rule/life, and why does it reach beyond one city? If it fails, demote.
- Cross-day check: if yesterday's lead is the same cluster, it can lead again only with a material new fact and escalation; otherwise demote to must-read or brief. No actor/institution leads three days running unless it is a system-level event (war, major ruling, institutional change); day four must change.
- Proportions: lead + must-reads ≤ ~45% of the edition; any one actor/event ≤ ~35%; international not less than home coverage; do not fill a silent desk.
- Finish by re-reading the thesis against the lead. If the lead is merely "most talked about", replace it.

### Step 4 — Write the edition

- Length budgets, headline budgets, labels, idiom, spelling, banned phrases, local terminology, and section headings come from the **locale pack** and `references/format.md`. Budgets are ceilings, not targets. Delete any paragraph without new information.
- **Lead**: headline within locale budget, one-sentence opening/dek, body covering facts, turn/controversy, and global meaning. Do not force a fixed three-paragraph "fact–twist–home implication" formula.
- **Must-reads**: each 1–2 sentences of fact + consequence/blind spot + a judgment. An item that merely summarises the event is rewritten or demoted to a brief.
- **Leader**: one argument, opening on a concrete conflict/detail, concession aimed at the strongest opposing case (not a ritual "admittedly… but" paragraph), ends on a judgment or unresolved question. No "we shall see".
- **Briefs**: one line each, fact + consequence, no cliffhanger; grouped under active categories with localized headings.
- **Trade-offs**: honestly say what was cut, merged, or kept despite risk; no tool talk.
- **Watch list**: three concrete items with names, dates, or decisions.
- Anti-template: compare with the previous edition's opening, sentence patterns, and paragraph functions; change any repeat. Each major piece should contain at least one quotable judgment sentence.
- Never mention the database, classifier, translation engine, candidate pool, digest, model, AI pipeline, or these instructions in published copy. AI may be the subject of a story, never a description of the process.

### Step 5 — Self-check

Run the full checklist in `skills/daily-editor/references/checklist.md` (sixteen core questions plus extra checks). Fix before saving. The checklist covers thesis, lead choice, global test, filler, duplication, unverified claims, numbers/names, headline budget/form, banned phrases, strongest counterargument, honest trade-offs, length/new information, tone (not a press release or encyclopedia), must-read judgment, cross-day anti-template, quotable judgment, opt-out desks, celebrity gossip, image URLs, translation errors, title-only additions, single-source handling, ending, home-dateline cliché, and lead fatigue.

### Step 6 — Save and verify

- Write the Markdown file to `{{OUTPUT_PATH}}/{{DATE}}.md` with the required frontmatter (`date`, `generated_at`, `source_articles`, `title` filled from locale labels).
- Run the save command against the source file. Then run the show/verify command (or smoke URL check) and confirm the edition is stored and returns success.
- If saving fails: report the error and stop. Never claim it was saved; never hand-edit the database.
- Re-saving the same edition key replaces the row (upsert), which is expected.

### Step 7 — Report

Reply with three short lines only: saved path, source article count, one-sentence lead/judgment. Do not paste the whole edition into the chat.

## 4. Product boundaries

| Product | Owns | Must not become |
| --- | --- | --- |
| **Daily edition** | What happened today, who is affected, who decides, what it means, what to watch. | A culture review; a quota filler; a sportscast if sport is disabled. |
| **Science weekly** | Past seven days of science: research/findings, computer science/AI, climate/engineering, humanities/social science; commentary and selection. | A second daily paper; a weather forecast; a policy bulletin; hype over single studies. |
| **Culture monthly** | Literature/publishing, art/exhibitions, film/music, anime/manga/light novels, global leisure/live scenes; magazine pacing and voice. | A second news desk; government/politics/policy/hard news/sport; a PR leaflet; a gossip column; reviews of works not seen. |
| **Photo albums** | One visual subject/thread, 6–10 curated photos with factual captions, mandatory credits, links to related reports and publishers. | An unfiltered feed of all article images; a hotlinked gallery; a dump of one publisher's photos. |
| **Daily main desk vs culture magazine** | Main desk treats culture/entertainment/life as news: what happened, who is affected, new facts, relationship to the world. Magazine covers works, taste, scenes, and slow reading: what to read/watch/listen/visit and why. | Mixing the magazine's "what to spend an afternoon on" style into the daily, or the daily's policy/regulation/official-speech coverage into the magazine. |

## 5. Science weekly workflow (summary)

1. Confirm the issue date is a Saturday in the edition timezone (or nearest Saturday when backfilling).
2. Pull candidates once with `--date` and the configured limit; pools cover science & technology, special supplements, and humanities/social/citizen science (reference).
3. Triage: DUP, PR, EMPTY, SINGLE, NOT-SCIENCE (politics, finance, everyday weather unless it concerns science/technology/governance).
4. Write one sentence **"This week's judgment is …"**; lead and leader serve it. If material is thin, say so honestly rather than padding.
5. Write: standfirst, leader, weekly lead, category subsections (reference: traditional science; computing & AI; humanities/social science; climate & engineering; data/cybersecurity; 1–3 items each), trade-offs, three next-week items. Budgets come from the locale pack and skill format.
6. Self-check: every number/name/institution traceable; no opt-out desks; no tool talk; single lead; leader does not retell lead at length; single-source major finding flagged in trade-offs; scholar opinion labelled as opinion.
7. Save the issue, verify, reply in three lines.

## 6. Culture monthly workflow (summary)

1. Determine the most recent **completed** calendar month in the edition timezone; issue key `YYYY-MM`.
2. Pull candidates once across five pools (reference: literature & publishing; art & exhibitions; film & music; anime/light novels; global leisure & live scenes). Pools draw only from specialist culture feeds; government, general hard-news, business, sport feeds are excluded by allowlist.
3. Triage: DUP, NOT-CULTURE (government, politics, policy, legislation, elections, official speeches, fares, regulation, tenders, immigration, welfare, courts, crime, business, sport — hard kill), GOSSIP (private celebrity life unless tied to work/labour/money/industry — kill), PR (launch/open-box/promo unless it changes price, rights, safety, or creative ecosystem), REVIEW (single-episode/film/book/game review — background only; never write a review of an unseen work), EMPTY/TITLE-ONLY, SINGLE (never cover).
4. Write **"This month's judgment is …"**. Pick a cover through the four tests: crosses at least two ranges; has a concrete work/person/scene; has tension; leaves a next question. The most famous or most discussed is not automatically the cover. Home city is not the default cover; at least half of items come from outside the home region (coverage default; configurable).
5. Pull full summaries/bodies for 6–12 shortlisted items only, not every candidate. Read original where translation is weak.
6. Write a magazine, not the daily skeleton: editor's note (one argument), cover story with scene/work detail, five sections with substantive items (at least one literature and one art item unless the sourcing note explains a real shortage), a dated list of 5–8 things to read/watch/listen/visit/play, an editor's sourcing note (what was chased, dropped, risky, title-only, single-source), and a next-month preview. Reference total 4,500–6,000 characters in the source language; locale pack sets the equivalent.
7. Self-check with the 20-question-plus checklist in the skill references; save, verify, reply in three lines.

## 7. Photo album workflow (summary)

1. Optional screening (`--collect`): recent image-bearing articles → image download/prepare/cache → decision model answers six questions → deterministic verdict (`shortlist`/`review`/`rejected`) with review band.
2. Human composes an album JSON: one clear subject/visual thread, typically 6–10 photos, prefer `shortlist`/`review`, spread across sources, no single publisher dominating; every item has a specific factual caption and mandatory credit; no logos, promo art, screenshots, stock, or distressing images unless a deliberate public-interest decision.
3. Save/upsert from JSON: validates schema strictly (unknown fields rejected), caches local JPEG copies, aborts whole save on any failure so the previous album stays intact, and never calls the model.
4. Draft vs published: drafts are editable but hidden from channel, album pages, filters, counts, and front-page teaser. Front page shows only the latest published album; if none, the block disappears.
5. Takedown: delete removes album and items without touching articles or shared cached media; or re-save as draft to unpublish.
6. Public page shows breadcrumb, title, standfirst, date, theme, photo count, cover/lead photo, items in stored order, captions, credits, related article and publisher links, copyright notice, adjacent albums. Images come only from the local media endpoint; missing files fall back to the designed placeholder.

## 8. Failure protocol

| Situation | Required behavior |
| --- | --- |
| Digest command fails or returns empty | Report the error and stop. Do not invent an edition or use memory as facts. |
| A source is down | Ingestion records health failure and continues; edition still built from stored stories. |
| Translation fails or is low quality | Keep original text; mark pending/quality; editor reads original or hedges; never claim translation exists if it does not. |
| Classifier unavailable/over budget | Fall back to keyword rules, then source default; mark `pending_ai`; ingestion continues. |
| Photo model unavailable/disabled | `--collect` reports disabled/no_key/budget and exits non-zero without model calls or image downloads; album browsing/save still work. |
| Save command fails | Print error, exit non-zero, stop. Never pretend saved or edit DB by hand. |
| Stored edition file exists but cannot be saved | Move aside to a timestamped bad copy, report, regenerate; do not loop silently. |
| Thin candidate pool | Write honestly, shrink sections, or explain shortage in the sourcing note; never fill with PR or unrelated stories. |
| Push fails partway | Exit non-zero, do not mark edition as pushed, leave eligible for next dispatch tick; report in logs. |
| Edition published late or never | Dispatch ticks catch up a late issue on the next tick after its release gate; a due expected key still missing at the daily check triggers the missed-delivery alert (same channel, logged, non-zero). |
| Duplicate timer/session | Lock prevents overlap; second run exits cleanly or skips. |

## 9. Human-in-the-loop at launch

Start **manual with review**. Run the skill on demand for at least several editions, compare against the checklist, and inspect saved pages. Only then enable timers and push. Keep a human reviewer for:

- evaluation-set labelling and threshold approval;
- periodic spot checks of auto-generated editions;
- locale-pack style updates and banned-phrase lists;
- source health changes, credential rotation, and publisher takedowns;
- any decision to enable a new AI feature or model.

Automation should never be the first reader of a new format; it should be the last.
