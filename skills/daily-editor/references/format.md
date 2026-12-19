# Format and saving

## Frontmatter

Stable keys (do not localize keys):

```markdown
---
date: YYYY-MM-DD
generated_at: YYYY-MM-DDTHH:MM:SS+HH:MM
source_articles: N
title: {{LOCALE_PRODUCT_NAME}} | {{DATE_FORMATTED}}
---
```

- `date`: edition date in {{TIMEZONE}} matching the digest `date`.
- `source_articles`: digest `total` (number of candidate articles considered).
- `generated_at`: current time in {{TIMEZONE}} with offset.
- `title`: localized pattern from the locale pack (reference: "Editorial edition | YYYY年M月D日"), keep format consistent for list pages.

## Body skeleton (roles; headings from {{LOCALE_PACK}})

```markdown
# {{LOCALE_PRODUCT_NAME}} | {{DATE_FORMATTED}}

> One-sentence standfirst/dek, 40–60 reference characters (locale pack equivalent).

## {{LABEL_FRONT_PAGE}}

### {{LABEL_LEAD}} | Headline within locale budget

Lead body. Facts, turn/controversy, global meaning. Paragraph count/order not fixed; do not use the same three-paragraph formula every day.

### {{LABEL_MUST_READ}}

**Headline.** Fact + consequence/blind spot + judgment. 4–6 items.

**Headline.** A pure event recap with no judgment is rewritten or demoted to a brief.

**Headline.** Lengths and sentence patterns can vary; not every item identical.

## {{LABEL_LEADER}} | Headline within locale budget

Leader body, one argument, 4–6 paragraphs.

## {{LABEL_BRIEFS}}

### {{ACTIVE_CATEGORY_1}}
- One line each, fact + consequence, no cliffhanger.

### {{ACTIVE_CATEGORY_2}}
- One line each.
```

Continue only active categories. Close with:

```markdown
## {{LABEL_TRADEOFFS}}

What was cut, merged, or kept despite risk. No tool talk.

## {{LABEL_WATCH}}

- Three concrete items (names, dates, decisions).
```

## Reference budgets (source language)

Use the locale pack's equivalents; if the pack has no numeric budget, preserve the proportions and keep the edition tight.

- Standfirst: 40–60 characters.
- Lead: 250–380 characters.
- Must-reads: 4–6 items, 60–120 characters each.
- Leader: 600–800 characters, 4–6 paragraphs.
- Briefs: 12–22 items, 20–40 characters each.
- Trade-offs: 150–200 characters.
- Watch list: 3 items.
- Whole edition: 1,600–2,300 characters. Ceilings, not targets.

## Save and verify

```bash
{{SAVE_COMMAND}} --file={{OUTPUT_PATH}}/{{DATE}}.md
{{SHOW_COMMAND}} --date={{DATE}}
```

- Saving replaces an existing edition for the same date (upsert).
- On success, confirm the stored path/URL from the save command and that show returns the edition.
- On failure, report the error and stop. Never claim it was saved; never edit the database by hand.

## Markdown restrictions

The site's safe renderer supports a fixed subset; stay inside it:

- `#` to `####` headings (the leading `#` title is skipped on detail pages because the page already shows the title; keep frontmatter title authoritative);
- `>` blockquote paragraphs;
- `-` or `*` unordered lists;
- `**bold**`, `*italic*`, `` `code` ``;
- plain paragraphs.

Not supported: tables, images, raw HTML, footnotes, nested lists, links inside headings, multi-line quote paragraphs. Never include image URLs as facts or Markdown. Embedded HTML/scripts are rendered as text, never executed.

## Troubleshooting

- **Invalid date / missing frontmatter**: fix `date`, `title`, `source_articles`, `generated_at`; check `---` fences.
- **Empty body**: content must follow frontmatter; check blank lines.
- **Save fails because DB/table missing**: operator runs migrations; skill reports error and stops, does not hand-edit DB.
- **Existing file fails to save in automation**: operator/script moves it to a timestamped `.bad` copy and regenerates; manual re-run can use another date argument.
- **Locale labels missing**: ask publisher; do not default to another language's labels.
- **Thin candidate pool**: write honestly, collapse sections; do not fill with PR or unrelated items.

## Reply

Three lines only:

1. Saved path
2. Source article count
3. One-sentence lead/judgment

Do not paste the full edition.
