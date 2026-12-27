# Open Newsroom Blueprint

[![CI](https://github.com/alexleun/open-newsroom-blueprint/actions/workflows/ci.yml/badge.svg)](https://github.com/alexleun/open-newsroom-blueprint/actions/workflows/ci.yml)

**A language-agnostic blueprint for building a personal, AI-edited global newspaper from public feeds.**

This repository distills a working private newspaper project into reusable principles, editorial playbooks, agent skills, data contracts, and lessons learned. It is not a hosted news service and it does not contain scraped articles or credentials. It is a blueprint you can adapt to **your language, your home dateline, your desks, and your reader**.

The reference edition was a Traditional Chinese daily published from Hong Kong. Here, Hong Kong and Traditional Chinese are treated as **one possible localization** — not the default. On this repository and in every fork, the edition speaks the publisher's chosen language and treats the publisher's home city as one dateline among many.

> **If you are an AI agent, read [`AGENTS.md`](AGENTS.md) first.** The blueprint is written for humans to judge and approve, but the expected operator is a coding/ops agent that reads, decides within documented defaults, builds, schedules, and runs the edition. [`docs/16-agent-operating-contract.md`](docs/16-agent-operating-contract.md) defines the authority order, when to ask the human (one consolidated batch), when to decide and record the choice in `DECISIONS.md`, and what evidence each phase must produce. Humans: hand your agent [`templates/agent-kickoff-prompt.md`](templates/agent-kickoff-prompt.md).

---

## See it in action

![Starter kit preview: broadsheet newspaper layout rendered from a synthetic demo edition](assets/screenshots/starter-preview.png)

*Synthetic demo edition rendered by the stdlib-only starter kit in [`examples/minimal-python/`](examples/minimal-python/). No real news, publisher content, or credentials are included. Run it in under five minutes (Python 3 standard library only):*

```bash
cd examples/minimal-python
python3 digest.py --limit=3 --pretty > /tmp/digest.json   # 3 feeds → digest-contract JSON (--date defaults to today)
python3 save.py --file=samples/2026-12-19.md              # static synthetic sample: validate → safe HTML → upsert → preview
```

*`digest.py` returns the latest candidates per category; `--date` is optional and defaults to today in `--timezone`. The save sample has a fixed filename/date because it is a static synthetic file, not a live feed.*

---

## The thesis

1. **Judgment beats coverage.** A newspaper is not a feed with headings. Its job is to decide what deserves the reader's time, why, and what it means.
2. **Fast layer and slow layer are different products.** A rolling 24-hour edition covers what happened. Topics, a science weekly, a monthly culture magazine, and photo albums exist for subjects that deserve slower reading.
3. **Global first, home dateline second.** The reader's home city is a dateline, not the automatic centre of the world. Every major item must pass a global test.
4. **One edition, one argument.** Every daily edition carries a single central judgment. Every magazine issue carries a single monthly thesis. The lead, the leader, and the selection must serve it.
5. **Language belongs to the publisher and reader.** Output language, locale conventions, typography, headline budgets, idiom, and translation policy come from a configured **locale pack**. Nothing defaults to English or Traditional Chinese.
6. **Provenance is non-negotiable.** Every story keeps its publisher, original link, original text when translated, and a plain disclosure of what was converted or machine-translated. No full-article scraping, no paywall bypass, no implied authorship.
7. **AI is a desk tool, not the byline.** Models classify, translate, and help the editor read. The editorial skill makes the judgment, uses explicit checks, and measures any model before trusting it.
8. **Every automation has a fallback and an audit trail.** If a model, translation engine, feed, or save command fails, the edition still works or fails loudly — never silently with invented facts.
9. **Specify capabilities as testable requirements.** System changes are proposed, specified as requirements with scenarios, implemented, evaluated, and only then enabled.
10. **The operator is an agent; ambiguity has a default.** The human reads for judgment and approves irreversible steps. The agent implements and operates from the documented phases, asks open questions in one batch, decides the remaining gaps from documented defaults, and records every assumption in a decision log instead of stalling or inventing silently.

---

## What is inside

| Path | What it gives you |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | **Agent entry point**: read order, authority order, hard rules, ask-vs-decide, operating loop, report format. |
| [`docs/16-agent-operating-contract.md`](docs/16-agent-operating-contract.md) | How an agent fills specification gaps: defaults when the human is silent, decision-log contract, phase evidence, reliability rules, continuation between sessions, prohibited behaviours. |
| [`docs/01-philosophy.md`](docs/01-philosophy.md) | The editorial and product thesis; what the system rejects. |
| [`docs/02-system-architecture.md`](docs/02-system-architecture.md) | End-to-end architecture, components, command contracts, and data flow. |
| [`docs/03-editorial-operations.md`](docs/03-editorial-operations.md) | How the editorial desk works, roles, cadence, workflow, and failure protocol. |
| [`docs/04-selection-and-judgment.md`](docs/04-selection-and-judgment.md) | News values, clustering, kill/demote rules, cross-day fatigue, and edition-specific selection. |
| [`docs/05-style-and-fact-language.md`](docs/05-style-and-fact-language.md) | Voice, sentence craft, headlines, fact language, and how style is localized. |
| [`docs/06-category-classification.md`](docs/06-category-classification.md) | AI-first classification with rules fallback, audit fields, budgets, and the evaluation gate. |
| [`docs/07-topic-layer.md`](docs/07-topic-layer.md) | Cross-cutting topic desks and multilingual keyword tagging. |
| [`docs/08-language-and-localization.md`](docs/08-language-and-localization.md) | Locale packs, conversion vs translation, badges/disclosure, offline translation, and local search. |
| [`docs/09-ingestion-and-edition.md`](docs/09-ingestion-and-edition.md) | Source registry, feed ingestion, dedupe, scheduling, time zones, archive, and optional on-demand full text. |
| [`docs/10-editorial-products.md`](docs/10-editorial-products.md) | Daily edition, science weekly, culture monthly, photo albums, reviews, storage, and delivery. |
| [`docs/11-photo-desk.md`](docs/11-photo-desk.md) | Photo screening questions, verdict rules, review band, album curation, and copyright. |
| [`docs/12-data-model-and-specs.md`](docs/12-data-model-and-specs.md) | Tech-agnostic data model, invariants, digest/save contracts, and spec-driven workflow. |
| [`docs/13-automation-and-delivery.md`](docs/13-automation-and-delivery.md) | Scheduled jobs, agent invocation, full-text push, dedupe, budgets, and monitoring. |
| [`docs/14-operations-and-security.md`](docs/14-operations-and-security.md) | Deployment isolation, secrets, access, backups, rollback, untrusted input, and failure handling. |
| [`docs/15-adoption-roadmap.md`](docs/15-adoption-roadmap.md) | A phased path from zero to a running edition, with exit criteria and common pitfalls. |
| [`skills/`](skills/) | Ready-to-adapt agent skills: daily editor, science weekly, culture monthly, with reference files. |
| [`specs/`](specs/) | Distilled capability specifications written as requirements and scenarios. |
| [`templates/`](templates/) | Onboarding questionnaire, agent kickoff prompt, decision log, edition config, classification/topic/photo criteria, source registry, locale packs, and Markdown skeletons. |
| [`reference-case-study/`](reference-case-study/) | What the original implementation chose, its measured results, limitations, and lessons learned. |
| [`examples/minimal-python/`](examples/minimal-python/) | **5-minute runnable starter:** stdlib-only Python script fetching 3 RSS feeds into digest-contract JSON, plus a mock save script with validation, safe HTML rendering, upsert, and preview page. |
| [`examples/evaluation/`](examples/evaluation/) | **20-row synthetic classification boundary dataset** (`labels.sample.csv`) and a stdlib scorer showing agreement, per-class recall, and confusions — a copyable template for the real evaluation gate. |
| [`assets/screenshots/`](assets/screenshots/) | Screenshot of the synthetic starter-kit output used in this README. |

---

## Core design principles

### Editorial

- **One central judgment per edition.** Write it down before drafting. If the lead does not support it, change the lead.
- **Read all candidates before picking any.** Triage duplicates, empty summaries, garbled translations, PR, opinion, single-source items, and out-of-scope desks first.
- **One event appears once.** The lead, must-reads, and leader may echo each other; they must not retell the same facts.
- **The home dateline is a modifier, not a free pass.** Local relevance can raise an item, but it cannot be the only reason a local story leads.
- **Anti-template.** Consecutive editions must not share the same opening, sentence pattern, or paragraph function. A fixed skeleton is a failure, not a style.
- **Never invent.** People, numbers, quotes, dates, and causality come from the candidate material or are marked unknown.
- **Say what was cut.** A short "editor's trade-offs" note explains what was killed, merged, or kept despite risk.
- **No process talk in published copy.** The reader never sees the database, classifier, digest command, model, or skill instructions.

### System

- **Locale pack first.** All reader-facing text, length budgets, labels, date/number conventions, banned phrases, and tone examples come from the configured locale pack.
- **Original text is preserved.** Converted and translated fields sit beside originals; display text never destroys provenance.
- **Fallbacks at every boundary.** Model → keyword rules → source default. Machine translation → original text. Missing image → designed placeholder. Save failure → loud error and stop.
- **Cache by content hash.** Classification, translation, and photo scoring are cached and re-run only when inputs, model, criteria, or rules change.
- **Separate budgets per AI feature.** Classification, photo screening, and editorial runs cannot starve one another or block ingestion.
- **Evaluation before enablement.** AI classification must beat the rules and clear a measured agreement threshold on a labelled set before it is switched on.
- **Idempotent saves with portable sources.** Markdown/JSON files are the editorial source of truth; the database stores rendered HTML and indexes. Saving the same key upserts, never duplicates.
- **Untrusted input is data, not instructions.** Feed titles and summaries are never executed or followed as commands. Published HTML is escaped.
- **Isolate from other projects.** Separate app directory, database, URL path, and credentials; only `public/` is web-reachable; secrets live outside the web root and outside git.

---

## How the pieces fit together

```mermaid
flowchart TD
    LP["Locale pack<br/>language · labels · budgets · notices"]
    SR["Source registry"] --> ING["Ingestor<br/>parallel fetch · dedupe · health"]
    ING --> STORE["Content store<br/>originals · UTC · hashes"]
    STORE --> CLS["Classifier<br/>model → keyword rules → source default"]
    CLS --> TAG["Topic tagger<br/>multilingual keywords"]
    STORE --> TR["Language pipeline<br/>convert · translate · cache · disclose"]
    TAG --> DIG["Digest CLIs<br/>read-only candidate JSON"]
    DIG --> ED["Editorial skills<br/>daily · science weekly · culture monthly · photo desk"]
    ED --> SRC["Markdown / JSON source<br/>portable · versionable"]
    SRC --> SAVE["Save CLI<br/>validate · safe HTML · upsert"]
    SAVE --> WEB["Reader website<br/>fast + slow layers"]
    WEB --> PUSH["Delivery / push<br/>full text · dedupe · dry-run"]
    TR --> WEB
    LP -.->|configures| ED
    LP -.->|labels and notices| WEB
```

The editorial skills in this repository call **two contracts**: a read-only **digest command** that returns today's candidate pool as JSON, and a **save command** that validates, renders, and upserts the editor's Markdown. Implementations may use any stack; [`examples/minimal-python/`](examples/minimal-python/) is a working stdlib-only demo of both contracts. The full contracts are described in [`docs/02-system-architecture.md`](docs/02-system-architecture.md) and [`docs/12-data-model-and-specs.md`](docs/12-data-model-and-specs.md).

---

## Quick start

0. **(Optional, 5 minutes) Run the starter kit:** follow [`examples/minimal-python/README.md`](examples/minimal-python/README.md) — fetch three public feeds into digest-contract JSON, validate and save a synthetic edition with safe HTML rendering, and write a preview page (Python 3 stdlib only, no keys). Inspect `examples/evaluation/` next.
1. **Hand the repository to your agent.** Give it [`templates/agent-kickoff-prompt.md`](templates/agent-kickoff-prompt.md) with your context (edition name, reader, home dateline, language/locale, host, launch products, constraints). The agent must read [`AGENTS.md`](AGENTS.md) and [`docs/16-agent-operating-contract.md`](docs/16-agent-operating-contract.md) before writing anything.
2. **Answer the onboarding questions once.** The agent asks any unanswered items from [`templates/onboarding-questionnaire.md`](templates/onboarding-questionnaire.md) in one consolidated batch with recommended defaults. Anything left unanswered is decided from the contract's defaults and recorded in the adopter's `DECISIONS.md` (template: [`templates/decision-log.md`](templates/decision-log.md)) — the agent does not stall or invent silently.
3. **Phase 0 — agent fills configuration:** edition config from [`templates/edition.config.example.yaml`](templates/edition.config.example.yaml), a new locale pack from [`templates/locale-packs/`](templates/locale-packs/), and a verified source registry from [`templates/source-registry.example.csv`](templates/source-registry.example.csv) (15+ healthy feeds across 3+ regions and 2+ languages).
4. **Phase 1 — agent builds the thin vertical slice:** isolated app tree, database, ingest → store → digest JSON → save CLI → one reader page; it verifies with real feeds and fixture/smoke checks. See [`docs/15-adoption-roadmap.md`](docs/15-adoption-roadmap.md).
5. **Phase 2 — agent resolves the skills and runs manual editions:** placeholders bound to your commands/paths/locale pack; run the daily skill on real candidates for several editions and review against the checklist before automating anything.
6. **Phase 3–4 — slow layer, then automation with gates:** topics, science weekly, culture monthly, photo albums; then generation timers, availability-driven delivery dispatch + missed-delivery check, classification backfill; each AI feature enabled only after its evaluation gate passes and the result is recorded.
7. **Phase 5 — hardening:** backups with a tested restore, rollback, log rotation, monitoring, handover. Each phase ends with verification evidence recorded in `DECISIONS.md` and a short report in the format defined by `AGENTS.md`.

> **Agent compatibility:** [`AGENTS.md`](AGENTS.md) is the entry point for any coding agent (OpenCode, Claude Code, Codex, Cursor, etc.). The [`skills/`](skills/) folders use the common `SKILL.md` + `references/` layout supported by local skill folders. Every skill is a template with `{{PLACEHOLDER}}` bindings — the agent resolves them to your commands, paths, and locale pack before use.
>
> **Language note:** the skills are deliberately written in English so they are easy to review on GitHub. They contain an explicit rule that **published output must be written in the configured edition language/locale**, not in the language of the instructions.

---

## Language-native by design

GitHub's working language is English. The newspaper is not.

- The **repository** (docs, specs, code, commit messages) is in English.
- The **product** is in the publisher's chosen language and locale, driven by a locale pack.
- A locale pack defines: language tag, text direction, date/number/currency formats, headline and body budgets, voice guidance, banned phrases, local vocabulary and proper-noun conventions, labels for the edition skeleton, translation notices, and badge text.
- Multiple editions (for example, a diaspora edition in another language) can share one content store and source registry, each with its own locale pack, product set, and editorial skill configuration.
- There is **no default "Chinese-first" or "English-first" assumption** anywhere in the data model. Original-language text is always retained; conversion and translation are explicit, disclosed layers.

See [`docs/08-language-and-localization.md`](docs/08-language-and-localization.md) and [`templates/locale-packs/`](templates/locale-packs/).

---

## Provenance, ethics, and what is not included

This blueprint is an independent distillation of editorial methods and system design. It intentionally excludes:

- credentials, API keys, database passwords, bot tokens, personal hostnames, and private network addresses;
- the original publisher feed registry as a required dependency;
- scraped full articles, stored news images, or real edition content;
- any claim that adopting this blueprint grants rights to republish third-party content.

Every story must link to its original publisher and preserve attribution and copyright. Summaries are metadata and editorial commentary, not replacements for reporting. The optional private on-demand full-text mode described in [`docs/09-ingestion-and-edition.md`](docs/09-ingestion-and-edition.md) is for a personal reader only, never republishes publisher text, never bypasses paywalls or logins, and respects publisher terms.

---

## Reference edition snapshot

The methods here were distilled from a private daily newspaper that ran on a home server with:

- 117 registered publisher feeds across Hong Kong, Taiwan, Japan, Europe, the Americas, the Middle East, Africa, Asia, and Oceania;
- a 24-hour fast edition, category desks, archive, search, topic desks, weekly science edition, monthly culture magazine, photo albums, and full-text Telegram delivery;
- a 160-article classification evaluation where AI agreement with reviewed labels rose to 90.00% (then 88.75% after a boundary clarification) versus 61.25% for keyword rules;
- local offline translation, cached photo screening with a review band, and an evaluation gate requiring shortlist precision ≥ 0.90 before automatic photo shortlisting;
- systemd timers, a schedule gate, budgeted AI call ledgers, and isolated deployment.

Those numbers describe one implementation, not universal guarantees. Read [`reference-case-study/`](reference-case-study/) for the architecture choices, evaluation details, limitations, and lessons that carried into this blueprint.

---

## Contributing and licence

Contributions are welcome: new locale packs, improved editorial references, additional capability specs, evaluation datasets with clear provenance, and adoption notes from other languages and regions. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request.

This repository uses a split licence so the blueprint stays broadly useful while code-like artefacts stay easy to embed:

- **Documentation and editorial content** (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/`, `specs/`, `reference-case-study/`) — **CC BY 4.0**: share and adapt with attribution, including commercially. See [`LICENSE-DOCS.md`](LICENSE-DOCS.md).
- **Skills, templates, configuration examples, and any code/scripts** (`skills/`, `templates/`, and future executable code) — **MIT License**: use, modify, and redistribute freely. See [`LICENSE`](LICENSE).

If you prefer derivative editions of the documentation to remain under the same open licence, you can switch the documentation licence to CC BY-SA 4.0 before your first public release; the current choice (CC BY 4.0) is optimised for adoption.
