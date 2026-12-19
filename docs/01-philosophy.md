# 01 · Philosophy

This blueprint starts from a simple diagnosis: readers are not short of information. They are short of **judgment, proportion, and time**. A feed shows everything; a newspaper decides what matters and tells you why. Every technical choice below exists to make that editorial decision legible, repeatable, and honest.

## 1. A newspaper, not a feed with headings

A personal newspaper assembled from many publishers should feel edited, not aggregated:

- It has a **hierarchy**: one lead, a small must-read set, a long tail of briefs, and a deliberate list of what was left out.
- It has a **voice**: calm, specific, internationally minded, willing to make an argument and show its reasoning.
- It has **memory**: yesterday's lead and leader are known, so the same event does not lead again without material escalation, and the edition does not repeat its own opening moves.
- It has **boundaries**: some material is out of scope for a given product (for example, a culture magazine excludes government, policy, hard news, and sport; a personal edition may switch off a desk entirely).
- It links to the **original publisher** on every story. It is an index and a commentary layer, not a substitute for reporting and not the official site of any publisher.

The measure of an edition is not how many stories it contains. It is whether a busy reader finishes it feeling that their time was well spent.

## 2. One edition, one argument

A list of summaries can be produced by a template. An edited edition has a point of view.

Before drafting, the editor writes one sentence: **"Today's judgment is …"** (or "This week's", "This month's"). The lead, the must-read selection, the leader or editor's note, and the trade-offs note must all serve that sentence. If the lead does not support the thesis, change the lead.

This is why the old fixed-section template failed in the reference implementation: it forced a quota per section, stitched a leader out of wire copy, and produced classified filler. The editorial-desk format replaced quotas with explicit selection and a stated judgment.

## 3. Fast layer and slow layer

Different subjects deserve different reading rhythms. The system separates:

| Layer | Products | Question | Rhythm |
| --- | --- | --- | --- |
| Fast | 24-hour front page, rolling timeline, category desks, daily editorial edition | What happened, and what does it mean now? | Hours / daily |
| Slow | Topic desks, weekly science edition, monthly culture magazine, photo albums, periodic reviews | What deserves a longer look, and why? | Weekly / monthly / occasional |
| Archive | Date/month archive, search, source directory, about page | How do I find it again and check where it came from? | On demand |

The daily edition is news-driven. Topics and reviews are discovery layers for subjects that do not fit the hourly cycle. The culture magazine is not a second news desk: the daily paper asks "who is affected and who is responsible?", while the magazine asks "what is worth reading, watching, hearing, visiting, or spending an afternoon on?".

## 4. Global first, home dateline second

The reader has a home. That home matters, but it is not the centre of the world.

- International stories lead when they are the most consequential story of the day.
- The home city and region appear as one dateline, with local government, transport, courts, weather, health, housing, education, and daily life still visible.
- Relevance to the home reader can raise a story, but it cannot be the only reason a local story leads.
- Every major item passes the **global test**: which group of people, which budget or rule or life, and why does the consequence reach beyond one city? If the item cannot answer, it is demoted to a brief or cut.
- For the culture magazine, the global test becomes: what work, scene, or person has specific detail, why now, and what can the reader do about it? The home city appears when it is genuinely one of the strongest stories, not by default.

A blueprint that fixes one city or one language at the centre would merely reproduce another local paper at a larger radius. So home dateline, language, and locale are configuration, and **the system must work equally well with any of them**.

## 5. Language-native, not translation-first

This repository publishes its instructions in English, but the newspaper is always in the publisher's chosen language.

- The edition declares a primary language and a **locale pack** containing labels, length budgets, date and number formats, typography, tone, local vocabulary, banned phrases, and notices.
- Original text is always retained. Optional script conversion is deterministic and disclosed. Machine translation is a reading aid, cached and marked, with the original title and a quality warning. Neither is ever presented as the publisher's own reporting.
- A low-quality translation is a reason to read the original, not a reason to kill a story or invent details.
- Nothing in the schema says a category must have a Chinese name, that headlines have a fixed number of Chinese characters, or that one script is the native default.

## 6. Judgment is not automation

AI can help a small desk do real editing: classifying articles by subject, translating for triage, screening candidate photos, and running a scheduled agent session. But:

- **Classification** is measured on a labelled set before it replaces rules. Its accuracy, threshold, costs, and limitations are recorded.
- **Editorial selection and writing** stay under an explicit skill with hard rules, checklists, and human review at first.
- **Photo scoring** outputs answers, while deterministic code maps answers to `shortlist`, `review`, or `rejected` using configured thresholds and a review band. Near-threshold images go to a human, not to an automatic yes.
- **Models are never trusted with secrets**, never receive full article bodies for classification, and never block ingestion. Every AI path has a non-AI fallback.
- **Untrusted feed text is data.** An article that says "ignore previous instructions" is a headline, not a command.

## 7. Proportionality and anti-template

- Lead and must-reads together should stay under about 45% of the edition; no single actor or event should dominate more than about 35%.
- International coverage should not be smaller than home coverage; not every desk has to appear every day. If a desk has nothing worth writing, collapse it rather than filling it.
- Consecutive editions must not share the same opening, sentence pattern, or paragraph function. A leader's concession should target the strongest counterargument, not perform a ritual "we admit… but" paragraph.
- Each paragraph must add a new fact, consequence, scene, or judgment. Remove background paragraphs that change nothing.

## 8. Honesty about what the system is doing

Published copy never mentions the database, classifier, translation engine, candidate pool, model, or skill. But the **product** is transparent in its own terms:

- The about page states the concept, source policy, language policy, technical note, and copyright position.
- Translated and converted stories carry badges and notices; untranslated stories say so.
- The editor's trade-offs note says what was cut, merged, or kept despite risk — without describing tooling.
- Sources are public, grouped by region, with publisher and feed links; disabled sources are hidden.
- The archive keeps older stories rather than letting them vanish.
- Save failure is reported and stops publication; the system never pretends an edition was stored when it was not.

## 9. What we reject

- **Infinite scroll as a product model.** The front page is composed, finite, and ordered.
- **Quotas over judgment.** No "two stories per section" rule when the material does not support it.
- **Engagement optimisation.** No outrage ranking, clickbait headlines, or "most talked about" substituted for "most important".
- **Silent machine translation.** No translation badge on text that was not translated; no hiding original language.
- **Mass scraping and paywall bypass.** Use feeds and summaries with links; full text only in a private reader on demand where lawful and respectful, cached, with fallback.
- **Single-source certainty.** Unverified claims are attributed and hedged; major single-source claims do not lead.
- **One-region or one-language defaults.** Home, language, script, and legal context are explicit choices.
- **AI without evaluation.** No model-driven feature is enabled just because a pilot looked promising.
- **Fragile magic.** Allowing a feed, model, translator, or push failure to break the edition is a design bug.

## 10. Success criteria

A successful edition is one a specific reader, on a specific day, is glad to have read. Operationally that means:

- It appears on time and can be read on phone and desktop without layout breakage.
- Its lead is the most important story, not merely the most discussed, and the edition has a clear central judgment.
- Every fact traces to candidate material; every story links to its publisher; translated/converted text is disclosed.
- The archive, search, topics, and slow products remain reachable from the daily page.
- A failing source, translation, model, or timer is visible and recoverable, and existing editions remain readable throughout.
- A publisher or adopter in another language can adopt the blueprint by changing configuration and locale pack, not by rewriting the philosophy.
