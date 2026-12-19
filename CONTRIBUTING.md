# Contributing to Open Newsroom Blueprint

Thank you for helping improve this blueprint. The goal is to keep it **language-agnostic, implementation-neutral, and editorially honest**.

## What we welcome

- New or improved locale packs (`templates/locale-packs/`) for languages, scripts, and regions not yet represented.
- Editorial reference improvements that make a rule more portable across languages instead of more specific to one city.
- Additional capability specs or clarifications with concrete scenarios.
- Evaluation methods, labelled-set templates, and anonymised results under a clear methodology.
- Adoption notes describing what changed when the blueprint was adapted to another language, stack, or region.
- Security, privacy, and accessibility fixes in templates or skill instructions.

## What to avoid

- Real credentials, private hostnames, personal data, or unredacted logs.
- Scraped article text, stored publisher images, or proprietary datasets unless their licence and provenance are explicit and compatible with this repository.
- Content that hard-codes one language, city, timezone, or political perspective as the default.
- Claims that a model or translation method is "accurate" without a measured evaluation and stated limitations.
- Editorial rules that encourage invention, plagiarism, paywall bypass, or hiding machine translation.

## How to contribute a locale pack

1. Copy the structure of an existing example in `templates/locale-packs/`.
2. Fill every required field explained in `templates/locale-packs/README.md`.
3. Mark budgets, examples, and style notes as **illustrative defaults**, not universal rules.
4. Do not copy another edition's place names, politics, or slang unless the pack is explicitly for that place.
5. Open a pull request describing the language, locale, script, and any open questions.

## Editing guidelines

- Write repository docs in English. Product/output examples may use other languages to demonstrate localization.
- Prefer imperative, testable requirements ("The system SHALL…") in specs.
- Distinguish clearly between **principles** (portable) and **examples** (one implementation).
- Keep secrets out of examples; use `{{PLACEHOLDER}}` or `CHANGE_ME`.
- When changing a rule, explain the failure it prevents or the scenario it covers.

## Pull request checklist

- [ ] No secrets, personal data, real article content, or unlicensed media.
- [ ] Language/locale assumptions are configurable or clearly marked as examples.
- [ ] Any new spec requirement has at least one scenario.
- [ ] Links are relative within the repository where possible.
- [ ] Editorial claims are framed as judgement or method, not established fact about a named living person.

## Licensing of contributions

By contributing, you agree that:

- documentation and editorial content contributions are licensed under **CC BY 4.0** (`LICENSE-DOCS.md`);
- skill, template, configuration, and code/script contributions are licensed under the **MIT License** (`LICENSE`).

Only contribute material you have the right to license this way. Do not paste third-party article text, images, or datasets without compatible permission and clear provenance.

## Reporting issues

Use a GitHub issue with: what you tried, what you expected, what happened, and which document or skill file is affected. For security or privacy problems, follow `SECURITY.md` instead of opening a public issue with sensitive details.
