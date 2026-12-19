# Classification evaluation case study

This records how the reference implementation evaluated AI category classification before enabling it. It is a worked example of the gate in [`docs/06-category-classification.md`](../docs/06-category-classification.md) and [`specs/classification.md`](../specs/classification.md). Numbers are specific to that edition; use the method, not the thresholds, for yours.

## 1. Why the gate existed

The first content classifier was purely local keyword rules across the ten categories in Traditional Chinese, English, and Japanese. It reduced dependence on source default categories, but rules still misfiled many articles: revenue/share-price stories in technology, celebrity/politics stories in the wrong regional desk, PR in entertainment, etc. In a 160-article evaluation, rules agreed with reviewed labels only **61.25%** of the time.

A decision model (`choice` question over the ten category descriptions) was piloted on 108 articles from one day and looked promising. The gate made the decision evidence-based:

- labelled set of at least 150 real articles, including spec scenario cases;
- proposed labels from a strong model **different** from the tested decision model;
- editor reviews every row where proposal disagreed with rules plus a random sample of at least 50 agreements;
- AI must reach ≥85% agreement with ground truth and beat the rules;
- record confusion, threshold sweep, tokens, latency, failures, and limitations;
- re-run after any model or criteria change.

## 2. Building the labelled set

- Tooling sampled 160 real articles from enabled sources over the previous 30 days (seed `20261121`), round-robin by source after including 19 scenario rows covering known boundaries.
- Scenario rows included: technology-feed revenue story → business; foreign politics in a regional feed → international; general home feed entertainment → entertainment; specialist science feed with no strong keyword match → keeps source default when model unavailable; political figures on variety shows / celebrity stories as entertainment or cross-border boundary cases.
- Columns: `id, source, title, summary, rules_category, label_proposed, proposed_by, label_final, note`. Summary capped at 500 characters (matching what the classifier sees).
- A strong chat model (different from the tested decision model) proposed labels using the same criteria JSON. It disagreed with rules on 62 rows and agreed on 98.
- Editor review: all 62 disagreements + random 50 agreements = 112 rows reviewed; reported corrections = 0. Ground truth therefore equals `label_proposed` for all rows (blank `label_final` means proposal accepted). This is itself a limitation: not every row was independently human-labelled.

## 3. Run r1 (initial criteria)

- Model: the free reference decision model (`jev-1.13-free`); 160 articles in 8 batches of 20; 160/160 answered, 0 failures.
- **Agreement:** rules **61.25%**, AI **90.00%**.
- Per-category recall (AI / rules): home 91/45; international 96/86; regional 50/13 (n=8); business 88/41; technology 86/68; science 86/64; sport 100/50; life 100/20; culture 100/43; entertainment 93/50 (percentages).
- Usage/latency: 116,645 input tokens, 14,903 output tokens, 8 batches, 9 HTTP requests (one batch retried once); per-batch latency p50 ~429 ms, max 580 ms.

Threshold sweep (r1): agreement was highest at 0.0 (90.00%, 160 articles) and fell with higher thresholds (0.5 → 89.38%, 0.7 → 85.63%, 0.9 → 78.13%, 0.95 → 74.38%). Because higher confidence thresholds reduced agreement, choosing a high gate would have discarded good answers; `confidence_min = 0.0` was chosen and call failures still fall back.

## 4. Run r2 (boundary clarification)

r1 revealed a spec scenario failure: a variety-show/entertainment item involving political figures from a Taiwan entertainment feed was labelled entertainment by the proposer but classified as cross-strait by the model. Criteria were clarified:

- **regional/cross-strait**: explicitly excluded stories whose main subject is a TV show, film, music release, concert, or celebrity appearance, even when politicians or the region are mentioned.
- **entertainment**: explicitly stated that politicians/public figures appearing on variety shows, performances, or entertainment news remain entertainment; judge the activity and main subject, not the person's job.

Run r2 on the same 160 rows:

- **Agreement:** rules **61.25%**, AI **88.75%** (still ≥85% and > rules); 4 batches, 160 answered.
- Per-category recall (AI / rules): home 91/45; international 96/86; regional 63/13; business 76/41; technology 82/68; science 86/64; sport 100/50; life 100/20; culture 100/43; entertainment 93/50.
- The boundary scenario was fixed (classified entertainment, confidence 0.91).
- Overall agreement dropped 1.25 points; some adjacent business/technology cases moved, interpreted as model variance plus criteria trade-off. Accepted and kept r1 for comparison.
- Threshold sweep (r2): 0.0 → 88.75%, 0.5 → 87.5%, 0.7 → 84.38%, 0.9 → 76.25%, 0.95 → 73.75%; `confidence_min = 0.0` retained.

## 5. Storage and production behavior enabled by the gate

- Per article: category, `category_method` (`ai|rules|default`), model, confidence, probabilities JSON, input hash, classified time, pending flag.
- Batch 20–40 articles per request; title + feed summary sent (≤500 chars), never full bodies.
- Separate classification ledger; hourly/daily call budgets (conservative defaults, e.g., 60/120 in sample config), retry only transient errors, 429 backoff honouring `Retry-After`, auth pause, circuit breaker.
- Fallback rows due to unavailability/budget marked `pending_ai`; pending queue processed later; historical `default` rows drained by hourly backfill capped at 3 calls/run (~120 articles at 40/batch) with 20 daily calls reserved for ingestion, oldest-first, resumable, status command.
- Topic tagging re-run after reclassification so topic surfaces agree.
- Re-run gate before any model switch (e.g., free→paid) or criteria change.

## 6. Limitations recorded

- Ground truth came from another LLM's proposals reviewed by the editor, not full independent human labelling; shared criteria definitions may inflate agreement.
- Small sample sizes for low-volume categories (regional n=8), wide confidence intervals.
- Boundary ambiguity remains in some cases; a single scenario fix can shift adjacent categories slightly.
- Free model may be withdrawn or rate-limited; rules fallback and queued pending classification keep the site working, but a replacement must pass the gate.
- Evaluation was a single 160-row set from one month of feeds; consider refreshing/expanding with new sources/languages and periodically re-sampling to catch drift.
