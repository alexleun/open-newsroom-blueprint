# 08 · Language and localisation

The single most important portability decision in this blueprint is this: **the newspaper speaks the publisher's and reader's language, not the language of the repository or of the reference implementation.** GitHub is English; the product is whatever the locale pack says. Traditional Chinese, English, Japanese, Arabic, Spanish, French, or any other language are all first-class by configuration.

## 1. Locale pack: the source of language truth

An edition declares:

- `language`: BCP 47 tag of the primary publishing language (e.g., `en-GB`, `es-MX`, `ja-JP`, `ar-EG`, `zh-Hant-HK`);
- `locale`: formatting/regional conventions (may be the same or separate);
- `timezone`: edition timezone for dates, issue keys, and schedules (often regional but configurable);
- `locale_pack`: path to the pack that supplies all reader-facing specifics.

A locale pack is a versioned config file (YAML/JSON; see [`templates/locale-packs/`](../templates/locale-packs/)) containing at least:

| Field | Purpose |
| --- | --- |
| `code`, `name`, `direction` | Language/locale identity, display name, `ltr`/`rtl`. |
| `fonts` | Preferred serif/sans stacks or CSS variables for the broadsheet design. |
| `date`, `number`, `currency`, `time` | Formatting/parsing conventions used in labels and edition metadata. |
| `labels` | Reader-facing headings/labels for the edition skeleton (front page, lead, must-reads, leader, briefs, trade-offs, watch list, magazine sections, editor's note, badges). |
| `budgets` | Headline, lead, must-read, leader, brief, magazine cover/section/list budgets, **with the unit** (characters or words) and any min/max. |
| `style` | Voice notes, preferred syntax, punctuation rules, opening/closing guidance, 2–3 example paragraphs/headlines in the target language. |
| `banned_phrases` | Locale-specific filler, jargon, clickbait, ritual endings/concessions, red-flag full sentences. |
| `vocabulary` | Local terms, preferred translations, proper-noun/transliteration conventions, units. |
| `translation` | Notice text for machine translation, multi-hop warning, conversion notice, pending notice, badge text (`translated`, `converted`, `untranslated`). |
| `glossary` | Post-conversion/post-translation replacements (term → preferred local term), optional. |
| `product_names` | Names of daily edition, science weekly, culture monthly, photo channel in this locale. |
| `headline_examples` / `style_examples` | Illustrative examples in the target language — clearly examples, not news facts. |

Rule: if the pack lacks a field, the correct move is to **ask the publisher or use neutral conservative wording**, never to import another region's slang, political framing, or English idioms. The skill files contain no language-specific wordplay.

## 2. Original text is sacred

Every stored item keeps its source text:

- `title` / `summary` hold display text (possibly converted/translated depending on design), while `title_original` / `summary_original` keep the source text (or display fields keep original and translated fields sit beside them — whichever model you choose, both must be retrievable).
- `language` records the detected/source language (`zh-Hant`, `zh-Hans`, `en`, `ja`, etc. — adapt tags to your sources).
- `translation_status` / per-field translation rows record conversion/translation state, provider, error, and quality.
- Publisher URL and name are immutable provenance.
- Machine translation or script conversion never overwrites or deletes the original.

## 3. Script conversion vs translation

These are different operations and must be disclosed differently:

- **Script conversion** is deterministic for a language/script pair (in the reference, Simplified → Traditional Chinese via OpenCC, with a small glossary to fix Hong Kong wording after conversion). It is not translation. It is marked as converted (reference badge `簡`) and original retained. Convert in batches by line index with line-count validation; on failure store original and record error.
- **Translation** changes language and is probabilistic/approximate. It is marked translated (reference badge `譯`) with a clear machine-translation notice that the publisher's original is authoritative. If a translation goes through a pivot language (e.g., Japanese → English → Traditional Chinese in the reference), show an explicit multi-hop approximation warning and keep original available.

If your edition's language already matches the source, no conversion/translation is needed. If your locale uses two scripts by preference, make script normalization an explicit locale-pack option, not a hidden assumption.

## 4. Translation pipeline (local or configured service)

1. **Titles and summaries** are the priority. Translate them for recent articles in bounded batches after an allowed fetch/ingestion window, newest first, within a time budget; stop cleanly before exceeding it and leave the rest pending.
2. **Full bodies** are translated on demand when a reader requests it (and optionally opportunistically by a bounded worker), never as a prerequisite to show the original body. For a private reader, local models (the reference used Argos via CTranslate2, no API key, offline) avoid sending content away; an API translation service is allowed only by explicit config and policy.
3. **Cache per field**: article id + field + source language + provider/model; store translated text, status, error. Use stored results on later views; do not retranslate unchanged text.
4. **Glossary**: apply a locale glossary after conversion/translation to fix recurring local wording; keep entries short and targeted.
5. **Failure handling**: record failure without removing original text or blocking ingestion/pages; retry failed items later; keep original language badge until a title or summary translation succeeds.
6. **Search**: match translated titles/summaries/bodies as well as original text; searches in the edition language should find translated stories, and original-language searches should still work.

## 5. Disclosure in the reader UI

Badges and notices are driven by locale pack text, not hard-coded language names. The disclosure model (reference):

- **Native** text in the edition language: no language badge.
- **Converted** script: converted badge (reference `簡`), shows converted text.
- **Translated** story: translated badge (`譯`) and a machine-translation notice: the text is machine-translated and the original publisher is authoritative. Pivot/multi-hop translations add an approximation warning.
- **Deferred/untranslated**: keep source-language badge (e.g., `EN`, `日`) and show a notice that translation is pending/not available, plus original title. **Never show the translated badge or a translation notice implying translation exists when it does not.**
- Article page always shows original title when translated, original body access when body translated, and a prominent publisher link.
- Digest returned to the editorial skill includes original title/summary, translated fields, `language`, and `translation_quality` (`ok`/`low`/`none`) so the editor can read the original when needed.

## 6. Quality and editorial use of machine translation

Machine translation is a **triage aid**, not a source of truth.

- If `translation_quality` is `low` or the language is not the edition language, read the original where readable; rewrite in the edition language from the original. Do not drop a story just because the machine output is garbled.
- Never quote a garbled translation as a fact; check names, places, numbers against original.
- Keep the original title on the article page and clearly mark translated copy.
- For unavailable/low-resource language pairs, a pivot path is explicitly approximate; consider a better provider or human review for lead stories.
- Glossary fixes are iterative; add recurring mistranslations after review.

## 7. Multi-language and multi-edition setups

One content store can serve more than one edition:

- A source registry can hold feeds in many languages; each edition config chooses its locale pack, product set, desks, candidate pools, and schedule.
- Each edition's editorial skills run against its own locale pack and output directory; public pages use locale labels for navigation, masthead, and product names.
- Optionally expose a language/edition switcher; keep article provenance and language badges consistent per edition.
- Shared classification criteria may need per-edition category names/descriptions; keep criteria keyed by stable category slugs with localized names in packs.

## 8. Onboarding a publisher's language

1. Ask the questions in [`templates/onboarding-questionnaire.md`](../templates/onboarding-questionnaire.md): preferred language/script, region conventions, reading level, tone examples, local vocabulary, names/transliteration, units/currency, banned words, product names.
2. Build a locale pack from [`templates/locale-packs/`](../templates/locale-packs/); start from the example closest structurally, then replace every value.
3. Have the publisher read 2–3 generated sample headlines/paragraphs and correct voice/banned phrases before the first real edition.
4. Run the first daily edition manually in the target language; check labels, dates, numbers, headline budgets, and translation notices render correctly (including RTL if applicable).
5. Mark example style text clearly as illustrative; do not copy political/cultural examples from another locale pack into yours.

> The repository's English and Traditional Chinese/Hong Kong packs are **structural examples**, not defaults. A pack for any other language is as valid as either of them.
