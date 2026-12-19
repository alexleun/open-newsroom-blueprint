# 06 · Category classification

A feed's default category is the publisher's guess about its own section, not the subject of each item. A technology feed publishes earnings and share-price stories; a regional feed publishes foreign elections; an entertainment feed publishes a politician appearing on a variety show. Content-based classification exists so each desk reflects its subject. This document describes the distilled method; the actual categories and criteria live in [`templates/category-criteria.example.json`](../templates/category-criteria.example.json) and the edition config.

## 1. The cascade: AI first, rules fallback, source default last

For each new or updated article, assign a category in this order:

1. **Decision model `choice` answer** over the configured categories, using the article's **title and feed summary only** (truncated, e.g. ≤500 characters). If the call succeeds and the returned confidence meets `confidence_min`, accept it and record model, confidence, full probability distribution, and input hash.
2. **Keyword/rule classifier** if the model is unavailable, over budget, rate-limited, times out, or returns an invalid/low-confidence answer. Rules score weighted multilingual keywords; a sufficiently strong match wins, otherwise no rule match.
3. **Source default category** if neither step produced an answer.

If step 2 or 3 was used because the model was unavailable/over budget rather than because the model answered low-confidence, mark the article `pending_ai` so a later worker can reclassify it. Ingestion must never be blocked or delayed beyond the request timeout by classification.

Wordless or very short/garbled summaries should be flagged for `pending_review` rather than forcing a confident category when reasonable.

## 2. Category criteria design

Criteria are the heart of the classifier. They are versioned configuration, not prose hidden in code. For every category, write:

- **Subject description** — what the story's main subject is, not which publisher it comes from.
- **Boundary clarifications** — common misfiles and adjacent categories, especially where feeds and subjects disagree.

Reference criteria (generic adaptation; adapt names and definitions to your edition) illustrate the pattern:

- **Home/local** — the home city/region itself: local government and policy, council, livelihood, transport, housing, policing, weather warnings, community events.
- **International** — a place or actors outside the home country/region: foreign politics/elections, diplomacy, wars/conflicts, international organisations, social/economic events elsewhere.
- **Regional/cross-border (optional)** — the neighbouring country/region or relations between home and it; not for celebrity, sport, or market stories merely published by an outlet there. Do not use it for a story whose main subject is a TV show, film, music release, concert, or celebrity appearance even when politicians or that region are mentioned.
- **Business** — economics and markets: stock/ exchange-rate moves, interest rates, inflation, company revenue/earnings/mergers, property data, investment/fund products, economic statistics. **Company revenue or share-price stories belong to business even from a technology feed.**
- **Technology** — technology product, platform, chip, software, telecom, internet service, or cybersecurity incident. Plain product launches are technology, not science.
- **Science** — scientific finding or research: space/astronomy, biology/medical research, climate/environmental science, palaeontology/archaeology. Not plain product launches or routine health tips.
- **Sport (optional)** — matches, results, athletes, teams, transfers, competitions. In the reference personal edition this category was disabled; keep it only if your edition covers it.
- **Life** — practical everyday life: food/dining, promotions/shopping, travel, consumer advice, health tips, household, education, commuting, pets, gardening.
- **Culture** — arts and culture: literature, books/publishing, visual arts/exhibitions, museums, heritage/tradition, religion, language, history.
- **Entertainment** — show business: performers, celebrities and private lives, film/TV works, music, variety shows, concerts. **A TV, film, music, variety-show, or celebrity story stays entertainment even when the people involved are politicians or public figures; judge the activity and the main subject, not the person's job.**

Rules for writing criteria:

- Describe the **subject**, not the source; tell the model it must judge by subject even though the source name is supplied as context.
- Use short, distinct descriptions; test shorter versions against the evaluation set if cost matters.
- Add explicit negative boundaries for every observed confusion (e.g., "not this category when…").
- Keep criteria in one versioned file referenced by config so they can be reviewed and diffed.
- Do not make categories so fine that a human editor cannot agree on labels.

## 3. Keyword rules (the deterministic fallback)

Rules are a safety net, not the primary classifier if you have a measured model. Keep them:

- **In one inspectable seed file and one database table**, per category, with multilingual keywords covering the languages your sources publish in (the reference supported Traditional Chinese, Simplified Chinese, English, Japanese).
- **Weighted**: weight 1 = normal signal, 2–3 = strong signal. Require a minimum strong score to reclassify away from the source default; a weak single mention must not.
- **Deterministic tie-break**: when two categories have equal strong score, choose by a fixed priority order; classification must not depend on feed order or DB row order.
- **Re-runnable**: a reclassify command supports dry-run and apply, is idempotent, reports changes and per-category counts, and updates topic links afterward so surfaces agree.
- **Explainable**: an explain/diagnose mode shows which keywords or model answers produced a decision.

## 4. Storage and reproducibility

Store per article at least:

- `category` (slug)
- `category_method` — `ai | rules | default`
- `category_model` — model name/version when AI was used
- `category_confidence` — returned confidence (if model gives one)
- `category_probabilities` — full distribution (optional but recommended for audit)
- `category_input_hash` — hash of the title+summary text sent
- `category_classified_at`
- `pending_ai` — true when fallback was used due to model unavailability/budget and should be retried

Caching rule: an article is reclassified only when its input hash changes, the configured model/criteria version changes, or an operator runs the reclassify command with `--force`. Therefore repeated runs give the same category without depending on model determinism, and repeated dry-runs/apply runs with unchanged inputs change nothing.

## 5. Evaluation gate (non-negotiable before enabling AI)

Do not enable AI classification merely because a small pilot looked good. Run a recorded gate:

1. **Build a labelled set** — at least 150 real articles from enabled feeds, stored as CSV with columns: `id, source, title, summary, rules_category, label_proposed, proposed_by, label_final, note`. Include scenario rows that encode known spec boundaries (e.g., revenue story in a tech feed → business; foreign politics in a regional feed → international; celebrity story in a general feed → entertainment; specialist article with no strong match → keeps source default when model unavailable).
2. **Label without self-grading** — have a strong chat model **different from the decision model under test** propose labels using the same criteria file; record `proposed_by`. The editor reviews every row where the proposal differs from rules, plus a random sample of at least 50 other rows, and writes the correct category in `label_final` where the proposal is wrong (blank means proposal accepted). Ground truth = `label_final` if filled, else `label_proposed`. Report how many rows were reviewed and changed; if many changed, the proposal/labelling prompt is not reliable and must be revised.
3. **Run rules and model** on the same set, using the same category names.
4. **Acceptance** — AI agreement with ground truth ≥ **85%** and higher than the rules. Record agreement, per-category recall, confusion matrix, token use, latency, failures, and the model/questions version.
5. **Threshold sweep** — compute agreement at several `confidence_min` values with the count of items classified by AI at each threshold. Choose the threshold by evidence, not habit. In the reference sweep, lower thresholds gave higher agreement (because the model's confidence was not well calibrated for filtering); they chose `confidence_min = 0.0` and relied on failure fallbacks instead. Document the reason.
6. **Iterate on criteria, not vibes** — fix confusion via explicit boundary clarifications and re-run the whole set under a new run id; keep earlier runs for comparison. Re-run after every model or criteria change and before switching from a free to paid model.
7. **Record limitations** — note when labels are model-proposed with editor review (not fully independent human labelling), small class sizes, ambiguous boundary cases, and model variance. Results live under an evaluation folder beside the change/spec, not in the production database.

> **Reference results:** on 160 articles, rules agreed 61.25% and the first model run 90.00%; after clarifying that a politician/public figure appearing on a variety show belongs to entertainment (not cross-border), run 2 fell slightly to 88.75% while fixing the boundary case; still above the 85% gate. The free model may be withdrawn; the rule fallback keeps ingestion alive and a replacement must pass the gate before enabling. Details in [`reference-case-study/classification-evaluation.md`](../reference-case-study/classification-evaluation.md).
>
> **Try the format:** [`examples/evaluation/`](../examples/evaluation/) contains a 20-row **synthetic** boundary-case CSV using the same columns and a stdlib-only scorer (`evaluate.py`) reporting agreement, per-class recall, and confusion pairs. It is an orientation template, not gate evidence — replace it with real labelled samples from your own feeds before enabling a model.

## 6. Budget, reliability, and credentials

- **Batch** 20–40 articles per request; keep count low with short criteria and cached results. At hundreds of new articles/day this is tens of requests/day, not thousands.
- **Timeout and retries** — short per-request timeout (e.g., 10 s); retry only transient failures (timeouts, 5xx, network) with small backoff; never immediately retry 429 or auth errors.
- **Rate limits and budget** — a call ledger records requests, tokens, status; configurable `max_calls_per_hour`, `max_calls_per_day`; on 429 back off (honour `Retry-After` if present) and queue remaining articles as `pending_ai`. The reference used conservative limits and a circuit breaker after repeated failures. Backfill of historical fallback rows runs in a throttled queue, capped per run, with a **reserve** of daily calls for ingestion.
- **Auth failure** (401/402/403) stops AI classification until fixed; ingestion continues on fallback. Log the condition without secrets.
- **Credential boundary** — key from environment or `.env` outside the repo and web root; never written to DB, logs, errors, or git. Only title and truncated feed summary are sent; never full article bodies or reader data.
- **No key/no network** — rules and source default still work; the site remains readable.

## 7. Server surfaces must agree after reclassification

When categories change, every surface uses the stored category consistently: category desks, front-page sections, rolling filters, archive counts/filters, search filters, RSS categories, topic surfaces (re-run topic tagging), and direct article pages. A story reclassified from technology to business must disappear from the technology desk and appear on business.

## 8. Failure modes and mitigations

| Risk | Mitigation |
| --- | --- |
| Garbled summaries (truncated, image-only, machine-translated in feed) | Flag short/garbled items; pass stored title/summary only; consider `pending_review` instead of forcing a category. |
| Ambiguous story at a category boundary | Write explicit boundary clarifications in criteria; use review/confusion report to find recurring ambiguity. |
| Silent drift after model/criteria update | Store model name/criteria version; re-run the evaluation gate on the same labelled set before switching. |
| Free/cheap model withdrawn or rate-limited | Configurable model; rules fallback; pending queue; backfill timer with budget; never block ingestion. |
| Budget exhausted by backfill | Throttled backfill, per-run cap, daily reserve for ingestion, separate ledger from photo scoring. |
| Label leakage / self-grading | Proposer model differs from model under test; editor reviews disagreements and a random sample; report limitations. |
| Evaluation set too small for some categories | Report per-class sample sizes and uncertainty; expand set before trusting low-volume categories. |
| Privacy | Only public article title/summary truncated; no full bodies, no reader data, no personal data. |
