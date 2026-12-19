# 07 · Topic layer

Categories answer "which desk does this belong to?" A story has one category. Topics are **editorial lenses that cut across categories**: a story can belong to several. They are the discovery layer for subjects that do not need a separate daily desk but deserve a place to browse slowly.

## 1. Why topics exist

The reference edition's ten categories could not express recurring reader interests that appear across desks: AI, large language models, open source, robotics, big issues, Japanese anime, science exploration, weather/climate, health, electronics/hardware, and cybersecurity. A security breach can be filed under home, international, business, or technology and still belong to the cybersecurity desk. A topic layer solves this without multiplying categories and destabilising navigation, archive, search, and classification.

Topics are for **enduring reader interests**, not trending hashtags or breaking events. Create one when:

- there is a steady enough flow of articles (otherwise the desk is empty most weeks);
- a curated keyword set can achieve useful precision without absurd maintenance;
- the topic cuts across at least two categories or serves a distinct reading mode;
- the publisher is prepared to review false positives periodically.

## 2. Registry and public surfaces

Each enabled topic has:

- stable `slug` (for URL use);
- localized display name (`name_local` or locale-pack label) and optional secondary/English label;
- description (one or two sentences shown on the directory);
- display `sort_order`;
- enabled state (disabled topics do not appear in navigation/surfaces);
- optional locale/edition scoping for multi-edition setups.

Public surfaces that must agree:

1. **Topic directory** — each enabled topic with description, story count, latest headline, link to desk; empty topics show an empty state or collapse.
2. **Topic desk** — stories for that topic with time filters (reference: all/week/month/year on topic index; week/month/all on desks) and pagination; empty state rather than broken layout.
3. **Front-page topic block** — shows each enabled topic with at least its name and latest eligible story; topics without eligible stories collapse without leaving an empty card or heading.
4. **Article page** — shows assigned topic links; articles with no topics omit the topic row entirely.
5. **Search/archive** may optionally offer topic filters; they must read the same link table.

Topics never appear for disabled categories/sources. If a desk (e.g., sport) is disabled, historical articles from it must not appear on topic pages, directory counts, front-page block, or article links, even if their text matches a topic keyword.

## 3. Keyword tagging rules

Topics are assigned by matching configured keyword rules against the article's **title and summary** (and optionally translated fields if configured). No LLM is required.

- **Multilingual rules** — cover every language your sources publish in (the reference included Traditional Chinese, Simplified Chinese, English, Japanese variants for cybersecurity). Missing a language silently drops coverage for those sources.
- **Chinese and other non-Latin scripts** can use case-insensitive substring matching (with care for short ambiguous words).
- **Latin-script keywords** such as `AI`, `LLM`, `GPU`, `NASA`, `PC`, `OSS` use word-boundary matching to avoid false positives inside other words (e.g., "said", "chair"). Define your own rule for caseless scripts/abbreviations.
- **Multiple topics per article** are allowed and expected.
- **Only enabled categories/sources** are considered for tagging and surfaces; disabled content never enters topic links.
- **Rules live in one inspectable place** (seed file + `topic_rules` table or equivalent), so an editor can review, add, remove, and re-seed without editing article rows by hand.
- **Phrase variants** matter: include local/regional terms, product names, and common abbreviations; avoid generic words that match unrelated stories (e.g., "attack" alone, "model" alone in general English) unless combined with other terms.

## 4. Rebuild and idempotency

A re-tag command re-evaluates existing articles against current rules and is safe to run repeatedly:

- running twice with unchanged rules produces identical links and counts (no duplicate `article_topics` rows);
- after a rule change, newly matching articles gain the topic and no-longer-matching articles lose it;
- after category reclassification, re-tagging runs so topic surfaces reflect the new enabled category state;
- ingestion runs the tagger after storing/triaging new items, or the scheduler triggers it after ingest;
- report per-topic counts and total links.

Recommended implementation: `topics`, `topic_rules(topic_id, keyword)`, `article_topics(article_id, topic_id)` with a unique constraint on the pair; delete/rebuild or diff-upsert inside a transaction.

## 5. Recommended reference topics (adapt or replace)

The reference used nine topics:

| Topic | Coverage |
| --- | --- |
| AI | AI products, policy, models, industry impact |
| LLM | Large language models, generative tools, releases, evaluation |
| Open Source | Open models, repos, Linux, developer ecosystems |
| Robotics | Humanoids, drones, autonomy, automation |
| Big Issue | Investigations, explainers, long reads, structural issues |
| Japan Anime | Anime, manga, voice actors, films, Japanese pop culture |
| Science Exploration | Research, space, physics, biology, climate |
| Weather & Climate | Typhoons, rainfall, heat, forecasts, climate (if not already a desk) |
| Health & Medicine | Medicine, vaccines, disease, public health |
| Electronics & Hardware | Chips, semiconductors, devices, batteries, hardware |
| Cybersecurity | Attacks, breaches, ransomware, malware, vulnerabilities, privacy leaks, critical infrastructure, cybercrime |

These are examples of enduring cross-cutting interests, not a required list. An edition in another region may choose entirely different lenses (e.g., migration, energy transition, local transport, a sport if covered, a language community) as long as the same precision and empty-state rules apply.

## 6. Evaluation and maintenance

Keywords are cheap but blunt. Run periodic checks:

- **Sample precision** — sample 30–50 articles per topic and count false positives; tighten ambiguous keywords or require phrase combinations.
- **Recall gaps** — scan recent articles not tagged for obvious misses and add variants; include synonyms in every source language.
- **Ambiguous short terms** — review words like "AI", "PC", "chip", "attack", "model" that produce false matches; use case/boundary rules or narrower phrases.
- **Source drift** — a new feed in a new language needs keywords seeded before launch; otherwise its articles will be invisible on topic desks.
- **Rule versioning** — treat a bulk rule change like a spec change: rebuild, report counts, spot-check before/after.
- **Editorial promotion** — if a topic ends up empty most weeks, merge it or demote it to a tag; if a topic becomes a major reading mode, consider whether it deserves its own product or weekly section.

Topics do not need an AI evaluation gate because they are deterministic and inspectable. They do need a human spot-check and a clear rule-editing surface.
