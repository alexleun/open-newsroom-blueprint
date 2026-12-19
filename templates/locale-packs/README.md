# Locale packs

A locale pack is the **single source of language and locale truth** for an edition. The repository's working language is English; the newspaper's language comes from its pack. Neither example here is a default — they are structural templates for two different locales.

| Example | Demonstrates | Status |
| --- | --- | --- |
| [`en-GB.example.yaml`](en-GB.example.yaml) | An English/UK pack with **words** as length units, British spelling, local vocabulary, labels. | Illustrative example; replace values for your readership. |
| [`zh-Hant-HK.example.yaml`](zh-Hant-HK.example.yaml) | A Traditional Chinese/Hong Kong port of the reference edition, using **characters** as units, local terms, conversion/translation badges/notices, banned phrases. | One concrete localization example, not the default. |

## Required fields

| Field | What it supplies |
| --- | --- |
| `code`, `name`, `direction` | Language/locale identity, human-readable name, `ltr`/`rtl`. |
| `edition_timezone` | Default timezone (edition config can override). |
| `fonts` | Serif body / sans labels stacks or CSS variables appropriate to the script. |
| `format` | Date, time, number, currency, unit, list/quote conventions. |
| `labels` | Reader-facing product names and skeleton headings: daily edition sections (`front_page`, `lead`, `must_reads`, `leader`, `briefs`, `tradeoffs`, `watch`), science sections, culture sections (`editors_note`, `cover_story`, `literature`, `art`, `film_music`, `anime_light_novel`, `leisure_live`, `list`, `sourcing_note`, `next_month`). |
| `budgets` | Length/headline budgets **with unit** for daily, science, culture, and small items. Use whatever is natural for the language (characters or words). Also state reference equivalents in docs. |
| `labels.badges` | Badge text for `converted`, `translated`, `untranslated_language_prefix`, `pending`. |
| `labels.notices` | Translation notice, conversion notice, multi-hop warning, pending notice, original-title prefix, publisher attribution/copyright lines. |
| `style_notes` | Short voice/register notes, punctuation/syntax guidance, opening/closing guidance. |
| `banned_phrases` | Filler, jargon, clickbait, ritual endings/concessions, and local red-flag phrases. |
| `vocabulary` | Preferred local terms, proper-noun/transliteration conventions, glossary (source term → preferred local term). |
| `product_names` | Localized names for daily, science weekly, culture monthly, photo channel. |
| `headline_examples`, `style_examples` | Illustrative examples in the target language — **never real news facts or copied political content**. |
| `frontmatter_title_pattern` | Localized title pattern for the daily edition (stable frontmatter keys stay in English). |

## Rules

1. **Do not leave a field blank if the skill needs it.** If a value is missing, the skill must ask the publisher rather than defaulting to English or another region.
2. **State units.** "Headline: 8–14" is meaningless without characters/words/syllables. Different writing systems need different budgets.
3. **All examples are illustrative.** Mark them clearly; do not copy political slogans, party names, or regional references from another pack.
4. **Banned phrases are concrete.** Include full phrases/sentences in the target language, not just abstract categories.
5. **Translation/conversion notices are user-facing.** They must be clear, honest, and mention that the original publisher is authoritative; multi-hop warnings must say the translation passed through an intermediate language.
6. **No secrets, no personal data, no news content** from real current events.
7. **One pack per language/locale/edition.** Multiple editions can share a content store with different packs; labels and budgets are per edition.

## Creating a pack

1. Answer sections 2 and 3 of [`../onboarding-questionnaire.md`](../onboarding-questionnaire.md).
2. Copy an example structurally, then rewrite every field from scratch in your language.
3. Check labels/budgets/notices by rendering a sample edition and a sample article page (including RTL if applicable).
4. Have a native reader/publisher review 2–3 generated headlines/paragraphs and the banned-phrase list.
5. Version the pack with the edition config; run manual editions before scheduling automation.
