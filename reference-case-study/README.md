# Reference case study

This blueprint was distilled from a private daily newspaper that ran on a home server (Raspberry Pi 5, Apache, PHP 8.4, MariaDB, systemd) for one reader. The original edition was published in **Traditional Chinese from a Hong Kong dateline** with 117 registered publisher feeds. That edition is **one localization**, not the template: here its language, home city, and regional desks are treated as configuration examples alongside every other possible language and place.

The case study records what was built, what was measured, what failed, and what carried into the blueprint. Secrets, personal hostnames, credentials, publisher content, and private network details are intentionally excluded.

## What the original implementation included

- **Ingestion**: parallel feed fetch, RSS 2.0/RDF/Atom by body sniffing, canonical URL hash dedupe, import window/per-feed cap, source health, fetch logs, schedule gate with holiday calendar, lock-protected runs.
- **Reader**: front page, rolling 24h, category desks, article page, archive, search, topics directory/desks, sources directory, about, RSS, freshness endpoint, weather rail, responsive/print CSS, designed placeholder for missing images.
- **Slow layer**: nine topic desks (AI, LLM, open source, robotics, big issues, anime, science, electronics, cybersecurity, plus weather/health), a weekly science edition, a monthly culture/literature/art/leisure/anime magazine, and a photo-album channel.
- **Editorial skills**: daily editor, science weekly editor, culture monthly editor, each self-contained and runnable in a fresh session with a digest command and save command.
- **Language pipeline**: OpenCC Simplified→Traditional conversion with a Hong Kong glossary, plus offline Argos/CTranslate2 translation for English (direct) and Japanese (two-hop via English, warned). Original text/title always retained; badges for converted/translated/untranslated; per-field cache; bounded title/summary worker; on-demand body translation.
- **Classification**: AI-first content-based classification with keyword fallback and source default; 160-article evaluation set; threshold sweep; budgets; backfill timer; pending queue; explain/reclassify CLI.
- **Photo desk**: candidate collection with per-source caps/dedupe, local image preparation/cache, typed decision-model questions, deterministic verdict with review band, labelled evaluation gate, JSON-based curated albums with local cached JPEGs and mandatory credits.
- **Delivery**: full-text Telegram push for all three products split into numbered messages under limits, dedupe state, test/dry-run/force, isolated bot credentials.
- **Operations**: isolated app tree with only `public/` served, Apache guard fragment, config/secrets outside webroot, localhost DB user, smoke/tests/feed audit, backups/rollback docs, logrotate, systemd timers.

## What was measured

| Measurement | Result | Interpretation |
| --- | --- | --- |
| Source registry | 117 registered feeds, 112 enabled at peak; 3 regions first-class; sport and one health source disabled | Broad global coverage; desk opt-outs reversible. |
| Classification eval (r1, 160 articles, 8 batches) | Rules 61.25%; AI 90.00% agreement with reviewed labels | Rules alone were barely better than half; model materially improved desk accuracy. |
| Classification eval (r2, after entertainment/regional boundary clarification) | Rules 61.25%; AI 88.75%; boundary scenario fixed | Clarifying criteria fixed a specific error at a small overall cost; still above 85% gate. |
| Confidence threshold sweep (r2) | Agreement fell from 88.75% at 0.0 to 73.75% at 0.95; `confidence_min = 0.0` chosen | Model confidence was not useful for filtering; fallback on call failure, not confidence, was better. |
| Label review | 112 of 160 rows reviewed (all 62 disagreements + 50 random agreements); 0 corrections | Labels were still model-proposed, not fully independent human ground truth — a recorded limitation. |
| Photo pilot (45 images, 31 sources) | 9 shortlist, 7 review, 29 rejected; 14 not news photo, 6 low quality, 5 low news value, 4 off-topic; 2/47 downloads failed (403) | Review band was necessary; promotional art dominates culture/anime feeds; pipeline designed for editor override and per-section reporting. |
| Photo gate | Precision ≥ 0.90 required before automatic shortlisting; thresholds provisional until evaluation set | Models answer questions; code decides verdict; humans curate albums. |
| Editorial format | Fixed nine-section template replaced by one lead + 4–6 must-reads + 12–22 briefs + leader + trade-offs + 3 watch items; 1,600–2,300 reference characters | Editorial judgment over quotas; the old template produced classified filler. |
| Source coverage | Nine regions: home, neighbouring region, Japan, Europe, Americas, Middle East, Africa, Asia, Oceania | Global-first front page with international before home; home as one dateline. |

## Why a blueprint and not a code dump

The original code was tailored to a specific host, runtime, language, region, and publisher list. What transfers is the **method and the contracts**:

- a language-agnostic locale pack concept;
- editorial skills with explicit rules/checklists and fresh-session command contracts;
- a three-tier classification cascade with an evaluation gate and audit metadata;
- deterministic topic and photo verdicts around model answers;
- an honest language pipeline with retention, disclosure, cache, and failure handling;
- an architecture with fallbacks, budgets, locks, safe rendering, idempotent upsets, and isolation;
- a phased adoption path and a list of pitfalls.

Those are in the root [`README.md`](../README.md), [`docs/`](../docs/), [`skills/`](../skills/), [`specs/`](../specs/), and [`templates/`](../templates/).

## Limitations of the reference evidence

- Classification labels were proposed by another LLM and editor-reviewed (112/160 rows reviewed, no corrections), not independently hand-labelled row by row. Agreement may be optimistic; some categories had small sample sizes (e.g., regional/cross-strait n=8). See [`classification-evaluation.md`](classification-evaluation.md).
- The classification pilot and r1/r2 used a specific decision model; results do not guarantee another model/locale will pass.
- The photo pilot was small (45 images, 31 sources) and not the full precision gate; thresholds are starting points only.
- Translation quality was usable but imperfect, especially the two-hop path; the original treated machine translation as triage aid and kept original authoritative.
- The original was a private single-reader site; public-hosting requirements (TLS, auth, legal review, rate limits) are documented as an upgrade path, not claimed as battle-tested there.
- Feed URLs and publisher terms change; adopters must verify feeds and legal constraints for their jurisdiction.

## Read next

- [`classification-evaluation.md`](classification-evaluation.md) — full gate method, r1/r2 results, confusion patterns, threshold choice, limitations.
- [`lessons-learned.md`](lessons-learned.md) — what changed over the project's life and why.
- [`original-system-snapshot.md`](original-system-snapshot.md) — reference architecture choices/map for the curious.
