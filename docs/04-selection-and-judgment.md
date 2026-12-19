# 04 · Selection and judgment

Editorial selection is the core product. This document states the rules portably; the daily skill's `references/selection.md` restates them for the agent, and the science/culture skills carry their own scope-specific extensions.

## 1. News values: four dimensions, 0–3 each

Do not use "most discussed" as a substitute for "most important". Score each candidate cluster on:

| Dimension | Question | High-scoring examples |
| --- | --- | --- |
| **Reach** | How many people are affected today or tomorrow? | Global users, a region, an entire industry, a city's public services. |
| **Consequence** | Is it an inconvenience, or does it change power, money, safety, or freedom? | Supply cut, court ruling, policy taking effect, war escalation, price/access change. |
| **Irreversibility** | Once done, is it hard to undo? | Death, expulsion, capacity relocation, institutional change, irreversible environmental damage. |
| **Global significance** | Does it change how we understand the world or affect people, money, rules, or security across regions? | Great-power relations, technology standards, climate thresholds, regional order, cross-border supply chains. |

**Home-dateline relevance** is a modifier, not a fifth automatic dimension. A story may qualify because it directly affects the home reader, but "the home reader will care" alone cannot justify a lead. Use it to break near-ties or raise a local item among equals.

**Celebrity/private-life stories** qualify only when they involve power, money, institutions, or public safety; otherwise leave them to an entertainment brief or cut them.

## 2. The global test

For every major item (lead, must-read, cover), answer in one sentence:

- **Who** — which group of people, in which region?
- **What** — which budget, rule, institution, supply chain, or life?
- **Why beyond one city** — why does the consequence extend beyond a single city?

If you cannot answer without stretching, demote the item to a brief or cut it. A local story does not need a fake global angle to be included; it can be a strong local item if it passes the consequence dimensions. The test prevents pretending every local story is global and prevents pretending the home city is the world.

Generic patterns to recognise:

- A service restricted in one market → local users' workflow plus a question of regional governance by a technology provider.
- Export controls → global supply chain, manufacturers in third countries, trade hubs.
- A major central-bank rate move → capital flows, currencies, mortgages and investment in other economies.
- A local education or health statistic → home students/families and public resources; a local story, not forced into a global frame.

## 3. Edition structure and proportions

Reference daily structure (ranges configurable via locale pack/edition config, structure preserved):

- **1 lead** — highest score, represents the day, supports the central judgment.
- **4–6 must-reads** — the strongest items across international, home governance, business, technology, science, culture; international must not be fewer than home; do not fill a silent desk.
- **12–22 briefs** — remaining items worth one line, grouped under active categories.
- **Trade-offs note** — what was cut, merged, or kept despite risk; honest standards.
- **3 things to watch** — concrete next-day items (names, dates, decisions).

Proportions and balance:

- Lead + must-reads ≤ about **45%** of the edition.
- Any single actor or event ≤ about **35%** of the edition.
- International coverage ≥ home coverage.
- Lead and must-reads are not just a recency ranking; a minor item must not outrank a mass-casualty or system-level event because it arrived later.

A fixed nine-section roundup with quotas is an anti-pattern: it stitches a leader from wire copy, forces empty sections, and hides editorial judgment. If a section has nothing worth writing, collapse it.

## 4. Clustering and source handling

One event = one entry. Before scoring, merge duplicates:

1. Group by people, institutions, places, and event keywords.
2. Keep the most detailed, most authoritative, most recent source as the anchor; note corroborating sources.
3. If numbers conflict, write "according to X" or omit; never average or invent a reconciliation.
4. One event appears once in the edition. Lead, must-reads, and leader may reference each other, but they must not retell the same set of facts in full.

Examples of clusters that commonly span desks: an executive quoted across business/tech/regional/entertainment feeds (merge into one story around the main axis); two court-hearing reports of the same case (merge, keep only what matters institutionally); a climate summit's opening, leaders' speeches, and report (merge into one brief or must-read).

## 5. Kill, demote, and hedge

| Type | Handling |
| --- | --- |
| Duplicate / same event | Merge into one cluster. |
| Configured opt-out desk (e.g., sport) | Kill; do not appear in edition, digest, topic surfaces, or direct article URLs when disabled. |
| Celebrity romance, paparazzi, pregnancy rumour | Not in main edition unless tied to power, money, institutions, or public safety. |
| Product launch, unboxing, promotion, PR | Unless it changes price, access/rights, safety, or public interest, skip. |
| Image-only or empty summary | Use title only; never add background, relationships, or investigation details absent from candidates. |
| Title-only item | Only facts supported by the title; disclose if material (especially in magazine sourcing note). |
| Machine translation clearly wrong/garbled | Check original; if readable, rewrite from original; if not, demote or drop. Never guess. |
| Opinion column, podcast, op-ed, contributed piece | Background only; not news. |
| Single-source item | Usable, but hedge in copy; never lead. Major single-source finding/claim must be flagged in trade-offs (or magazine sourcing note). |
| PR masked as research / press release | Treat as announcement, not independent finding; check for independent confirmation and label. |

Hedging language comes from the locale pack: "reported", "alleged", "suspected", "unconfirmed", "not yet announced". When you do not know, say unknown/unannounced/unverified rather than hiding behind "reportedly".

## 6. Cross-day fatigue

Read the previous edition (lead, must-reads, leader, watch list) before choosing today's.

- If yesterday's lead is the same cluster, it may lead again only with **material new facts** (new ruling, figure, appointment, sanction, casualty count, official decision) **and** escalating impact. Otherwise demote to must-read or brief.
- No single person or institution leads three days in a row unless it is a system-level event (war, major ruling, institutional change); the fourth day must change the lead.
- Today's central judgment must not repeat yesterday's. A new day needs a new angle or a different story.
- Compare openings, sentence patterns, and paragraph functions with the previous edition; consecutive editions must not use the same skeleton. If they match, rewrite.

## 7. Numbers, dates, and sourcing discipline

- Use only numbers that appear in the candidate material; no mental arithmetic presented as fact unless it is trivial and clearly derived, and never invent a base.
- A number needs a comparison to mean something (two days, ten years, before/after); avoid "sharply" or "significantly" without a figure. If no figure exists, write "not disclosed".
- Dates to the day; use "recently"/"earlier" only when the source cannot establish a date.
- Attribute claims to a named source, document, or study; never launder a claim into an unattributed fact.
- Distinguish a study's finding, an official's assertion, and a company's claim. Label scholar opinion as opinion.
- Do not write a reaction or quote that is not in the material.

## 8. Science weekly selection

Scope (reference; configure per edition): traditional science (astronomy, earth, palaeontology, life science, medicine); computer science (AI, large models, cybersecurity, robotics); climate and engineering (climate science, energy, environment, batteries, materials); humanities and social sciences (policy, international relations, society, ethics where tied to science/technology).

- Select for scientific substance, not publicity volume. A thin week is stated honestly, not padded with PR.
- Everyday weather forecasts, routine vaccination arrangements, funding workshops, institutional openings are public-service/health briefs, not science stories. A public-health event (e.g., disease elimination) belongs in international/health coverage, not dressed as a research finding.
- A policy or governance story qualifies only if it turns on a scientific/technical question.
- Label single-source major findings and preprint/unreviewed claims; distinguish peer-reviewed study, preprint, company result, and press release.
- The weekly lead goes to the item with the most scientific weight; if material is thin, a science-governance question may lead.
- Scope sections: reference uses traditional science; computing & AI; humanities/social science; climate & engineering; data/cybersecurity. Each takes 1–3 items, 60–120 characters-equivalent in the locale pack.

## 9. Culture monthly selection

### 9.1 Five pools (reference; adapt to locale)

1. **Literature & publishing** — fiction, poetry, essays, translation, publishing, bookstores, literary prizes, writers. Prefer a book's method, translation, publishing context, a prize's jury choice, a writer's working method/migration, cross-regional literary flows. Avoid publisher-blurb rewrites, interviews with no work detail, cultural policy/funding debates.
2. **Art & exhibitions** — museums, galleries, biennials, curation, sculpture, photography, installation, art market. Prefer curatorial choices, space, light, work relationships, an artist's method/material/body, biennial theme/controversy, market price/collection/power with works. Avoid previews with no news hook, celebrity-opening photos, gallery press-release rewrites.
3. **Film & music** — cinema, TV, streaming, records, concerts, awards, musicians. Prefer specific details of a film/album/show, award definitions and taste shifts not just winner lists, how streaming changes viewing, live atmosphere/sound/audience, craft/collaboration/lineage. Avoid box-office/preorder figures alone unless they illuminate taste or industry change, celebrity gossip/pregnancy/divorce/outfit, single-episode recap/variety fluff/red-carpet ranking.
4. **Anime, manga & light novels** — anime, manga, light novels, voice actors, doujin, games, IP, platforms, creative ecosystems. Light novels are a first-class reading culture, not an anime appendix; cover Japanese, Korean, Taiwanese, mainland Chinese, and English-language scenes. Prefer platforms/distribution (streaming, regional availability, subtitles/dubbing), industry (publishers, committees, studio labour, copyright), local/transnational creators, work phenomena (box office, awards, adaptation, social debate — not single-episode reviews), fan infrastructure (archives, doujin platforms, exhibitions, pop-ups, IP economy). Avoid weekly game updates/mobile events/model unboxing/voice-actor weddings unless labour or work-related, single-episode reviews/ratings/spoilers, PR "new character appears".
5. **Global leisure & live scenes** — food, travel, home, gardening, pets, crafts, design, city walks, exhibitions, performances. Prefer a small shop/market/drink/trail's change, travel as "why go, what you see, what changed in you" not an itinerary, design/material/light/body, lifestyle reasons not consumption lists, live scenes (exhibitions, theatre, concerts, festivals, book fairs). Avoid restaurant tasting/hotel PR/unboxing, health columns/medical advice/disease treatment, property prices/rent/welfare/government fees.

### 9.2 Hard boundary

The magazine excludes **government, politics, policy, legislation, elections, officials' speeches, fares, regulation, tenders, immigration/visas, welfare, courts, crime, international conflict, financial policy, hard news, and sport** — zero. If a cultural work touches policy, write the work, not the policy. It is not a second news desk and not a local culture page.

### 9.3 Cover tests

A cover must pass all four:

1. **Cross-range** — touches at least two ranges (e.g., literature, translation, publishing, popular culture).
2. **Concrete work or person** — a book, prize, film, person, exhibition; an abstract "phenomenon" without works is weak.
3. **Tension** — local/global, craft/platform, memory/new technology, individual/city.
4. **A next question** — ends with an unresolved question, not a conclusion.

Do not pick: government policy/fares/regulation/election; a story merely because it is from the home city (it must beat other regions on merit); a single celebrity's private life; a single exhibition/film review; an event that is only netizen reaction with no work or scene.

### 9.4 Global culture test and proportions

For every major item: What work/place/person is it? What concrete details? Why now? Which region/language/tradition? What can the reader do (read/watch/listen/go/play)? If unanswerable, demote to the list or cut. At least half of all items come from outside the home region (default coverage rule; configurable). The home city can be a cover only by proving it is stronger than the alternatives.

### 9.5 Editor's note, judgments, and review discipline

- The editor's note is an argument, not a cover summary or monthly roundup. It may use the cover as evidence but must not retell its facts. Before writing, answer: where did we spend our time this month? What deserves to remain, what is noise? If the reader remembers one sentence, what is it? If the answer is generic ("culture is important", "support creators"), rewrite with concrete works/scenes/feelings.
- Every small-section item ends on a real judgment, not "worth watching".
- Unseen work rule: never write "beautiful", "moving", "must-see" about a work you have not seen. Write only release, adaptation, funding, box office, awards, platform arrangements, or reported reactions. A review is not news.
- No gossip: private life only when tied to work, labour, money, or industry.
- Numbers conflicting across sources: juxtapose or omit; don't reconcile silently. Don't turn netizen posts into public opinion.

## 10. Quick decision table

| Question | If no | If yes |
| --- | --- | --- |
| Can I state today's one-sentence judgment? | Change lead / do not open the edition. | Make lead and leader serve it. |
| Is this the most important story, not merely most discussed? | Replace or demote. | Lead candidate. |
| Does every major item pass the global test? | Demote to brief. | Keep. |
| Is this the same cluster as yesterday's lead without material escalation? | — | Demote; change lead. |
| Is this a single-source major claim? | Hedging/attribution; flag in trade-offs. | Never lead. |
| Does this item repeat facts already told fully elsewhere in the edition? | — | Merge or cut. |
| Is the headline within locale budget, verb-led, specific, no clickbait? | Rewrite. | Keep. |
| Does the paragraph add a new fact, scene, or judgment? | Delete it. | Keep. |
| Does the copy mention the system/tools? | — | Remove. |
| Is the language, format, and idiom from the locale pack? | Fix before saving. | Ready for checklist. |
