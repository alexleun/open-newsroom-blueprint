# Capability specifications

These specs distil the reference project's OpenSpec capabilities into portable, testable requirements. Use them as a checklist when building or reviewing an implementation; adapt category names, languages, privacy model, and product set to your edition.

| Spec | Capability |
| --- | --- |
| [`platform.md`](platform.md) | Isolated deployment, config boundary, schema/migrations, registries, locale pack, time handling. |
| [`ingestion.md`](ingestion.md) | Scheduled non-overlapping feed ingestion, parsing, normalisation, dedupe, windows/caps, source health, fetch logs. |
| [`classification.md`](classification.md) | AI-first category classification with rules/source fallback, audit metadata, caching, budgets, evaluation gate, surfaced agreement. |
| [`language.md`](language.md) | Original text retention, optional script conversion, translation cache/disclosure, badges/notices, translated search, failure handling. |
| [`topics.md`](topics.md) | Cross-cutting topic registry, multilingual keyword tagging, idempotent re-tagging, topic surfaces. |
| [`editorial-products.md`](editorial-products.md) | Daily/science/culture digest and storage, upserts, safe Markdown rendering, editorial workflow boundaries, magazine/section rules. |
| [`reader.md`](reader.md) | Front page, rolling 24h, category desk, article, archive, search, sources directory, about/RSS, responsive/print/placeholder, attribution. |
| [`photo-desk.md`](photo-desk.md) | Candidate collection, image preparation/cache, typed decision questions, deterministic verdict/review band, precision gate, album model, public channel/album pages. |
| [`automation.md`](automation.md) | Schedule gate/catch-up/holidays, editorial generation automation, availability-driven delivery dispatch, missed-delivery check, dedupe/test/dry-run/failure semantics, backfill budgets. |

> Building this as an agent? Read [`AGENTS.md`](../AGENTS.md) and [`docs/16-agent-operating-contract.md`](../docs/16-agent-operating-contract.md) before using these specs.

## Format

Each requirement is written as `The system SHALL …` with at least one `WHEN … THEN …` scenario. Requirements describe observable behaviour, not implementation code. Where a requirement says "configured", the value must be readable from edition config or locale pack, not hard-coded.

## Using these specs in a change workflow

1. Copy the relevant spec file(s) into your project's spec directory (or keep them as a checklist).
2. For each change, write a short proposal (why, what changes, impact, out of scope) and a design (context constraints, goals/non-goals, decisions with alternatives, data model, failure handling, migration/rollback, risks).
3. Turn the deltas into tasks; implement behind flags for AI features; add fixtures/smoke checks.
4. Record evaluation evidence beside the change (labelled set, runs, confusion matrix, threshold sweep, limitations) before enabling AI.
5. Verify scenarios with tests/CLI/manual checks; then sync the changed requirements back to the main spec.
