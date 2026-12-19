# Lessons learned

The original project evolved through many spec-driven changes. These are the lessons that shaped the portable blueprint — each is paired with what changed.

## Editorial lessons

1. **A fixed multi-section summary template produces classified filler.** The first nightly summary required nine fixed sections and a quota of stories per category; it stitched a leader out of wire copy and could not express a lead, hierarchy, or reason for leaving things out. Replaced by an editorial-desk skill: one lead, 4–6 must-reads, a one-argument leader, 12–22 briefs, a trade-offs note, three watch items, and one central judgment.
2. **"Worth watching" is not a judgment.** Every must-read and magazine item needs a consequence or blind spot and a real judgment; if removing adjectives leaves a fact everyone knows, rewrite.
3. **The home city is a dateline, not the centre.** The first design treated home relevance as the fourth news-value dimension and placed home news before international. The change replaced it with global significance + a global test and moved international before home, keeping home as one dateline. The same applied to the culture magazine: global cover tests, at least half items outside the home region.
4. **A magazine is not a second news desk.** The monthly culture product works only with its own scope (literature, art, film/music, anime/light novels, global leisure), hard exclusion of government/politics/policy/hard news/sport, specialist source allowlists, cover tests, and a magazine structure; otherwise it collapses into city culture pages or policy commentary.
5. **Machine translation is a lead, not a source of truth.** Low-quality output needed `translation_quality` flags and the instruction to read the original; killing a story because its machine translation is garbled was a real failure mode. Original title/summary/language/URL must always stay available.
6. **Anti-template and cross-day fatigue are hard rules.** The same opening, sentence pattern, or paragraph function on consecutive editions; re-leading yesterday's cluster without material escalation; or the same actor leading three days running are realistic failure modes. Read the previous edition before selecting.
7. **Honest trade-offs build trust.** Saying what was cut, merged, or kept despite risk — without tool talk — is part of the editorial product.
8. **No process talk in copy.** Readers never see database, classifier, digest, model, translation engine, candidate pool, or instructions. AI can be a story subject only.

## System lessons

9. **Source default categories are wrong too often to trust.** Keyword rules were only ~61% accurate on the evaluation set; AI-first classification with explicit criteria boundaries reached ~89–90%. Both needed an evaluation gate before enablement.
10. **A pilot is not an evaluation.** The gate required ≥150 labelled rows, a different proposer model, editor review of disagreements + random agreements, ≥85% and beating rules, threshold sweep, confusion matrix, and recorded limitations. The r2 clarification shows a boundary fix can improve one case while slightly shifting others.
11. **Model confidence is not automatically a filter.** Raising `confidence_min` lowered agreement in the reference; the threshold had to be chosen from a sweep, not assumed. Failure-based fallback and pending queues were more reliable.
12. **Model answers should not be verdicts.** Photo screening stores answers to six typed questions; code maps them to shortlist/review/rejected using thresholds/margins and routes borderline cases to review. The precision gate (≥0.90) and reviewer override stay human.
13. **Separate budgets per AI feature.** Classification, photo screening, and backfills need their own call ledgers, limits, backoff, breakers, and daily reserve. Otherwise one feature starves another; ingestion must never block on a model.
14. **Deterministic fallbacks keep the site alive.** Conversion failure keeps originals; translation failure keeps original badges/text; classification failure falls back rules→source default; model outage pauses AI without breaking pages; save failure stops loudly.
15. **Don't mass-crawl full text at ingestion.** On-demand extraction on first open, reusing feed bodies, caching plain text, per-article locks, and summary fallback is respectful and light. For public editions, stay summary+link only.
16. **Translate/conserve honestly.** Script conversion is not translation; badges (`譯`, `簡`, `EN`, `日` in the reference) and notices must match reality; multi-hop translation gets an explicit warning; local Argos kept text on the host with no keys.
17. **Cache by content hash and model/version.** Unchanged articles/images should make zero model calls; reclassify/rescore only on input/model/criteria change; store method/model/confidence/hash/timestamps for audit.
18. **Search needs language-aware design.** MariaDB lacked a Chinese ngram full-text parser, so `FULLTEXT` would silently under-match Chinese; escaped `LIKE` over titles/summaries/bodies/translations was acceptable at this scale. Choose an index matching your language.
19. **Time zones and schedules are product, not plumbing.** Store UTC, display/day-boundary/schedule in the edition timezone; fetch around reading times; gate timer ticks with weekday/weekend/holiday windows; persistent catch-up only inside allowed windows; locks prevent overlaps; manual command bypasses gate.
20. **Disable desks reversibly.** Sport and its sources were disabled via state (`enabled=0`) and queries joined enabled registries, hiding them from every surface and direct URLs while keeping rows for easy restoration.
21. **Portable source plus stored HTML works well.** Markdown/JSON in an editorial project as versionable source, save CLI validates/renders safe HTML/upserts, site serves stored HTML; raw Markdown never exposed; embedded HTML never executed. Re-saving same key replaced, never duplicated.
22. **Isolation and secrets are part of the design.** Only `public/` served; guard denies app tree; config outside webroot; localhost-only DB user; timers/systemd units isolated; bot credentials read from external env and never copied/logged; generic error pages on DB/config failure.
23. **Automation after manual.** Generate editions manually and review against checklists first. Then add locks, skip-if-exists, bad-copy regeneration, timeouts, save/show verification, and timers. For push: full text split, numbering, dedupe, test/dry-run/force, record only after all messages accepted.
24. **Backups and rollback must be written and tested.** DB dump, media cache, editorial sources; scratch DB migration check; preview media cleanup by hash; rollback only this app's timers/fragments/tables. A backup never restored is a hope.
25. **Spec-driven changes with evaluation artifacts scale well for a small team.** Each change: proposal → requirement/scenario specs → design with real constraints/alternatives → tasks → evaluation/test evidence → archive/sync specs. Real host surprises (valid RDF served as `text/html`; no `mod_rewrite`; minimal PHP modules; free model limits unpublished) were captured in designs and changed the architecture.

## What carried into the blueprint

- All editorial rules, checklists, and skill structure, **generalized to a locale pack and command placeholders** so any language, region, and stack can adopt them.
- The AI classification gate, topics, photo screening/album model, translation/conversion honesty, ingestion/scheduling patterns, data model, automation/delivery, and operations/security guidance.
- The reference numbers and limitations as a **case study**, not as universal guarantees.
