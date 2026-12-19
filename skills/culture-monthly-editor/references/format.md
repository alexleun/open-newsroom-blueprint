# Format and saving

## 1. Frontmatter

```markdown
---
issue_month: YYYY-MM
generated_at: YYYY-MM-DDTHH:MM:SS+HH:MM
source_articles: N
title: {{LOCALE_PRODUCT_NAME}} | Cover headline (within locale budget)
standfirst: One-sentence introduction, single line, no line breaks.
---
```

- `issue_month`: required, `YYYY-MM`, reporting month, most recent completed month in {{TIMEZONE}}.
- `generated_at`: current edition-timezone timestamp; compute with `TZ={{TIMEZONE}} date +"%Y-%m-%dT%H:%M:%S%z"`.
- `source_articles`: candidate total actually read for the issue (digest `total`), not all month articles. Reference typically 150–300.
- `title`: localized product name + cover title; reference length 8–20 characters.
- `standfirst`: one sentence, reference 50–80 chars, single line, shown on home/index/issue pages. Do **not** repeat it as a `>` blockquote in the body (unlike the daily edition); the single-issue page already displays it.
- Do not add a second `>` intro in the body.

## 2. Magazine skeleton

Not a rigid template; adjust to the material, but every issue includes cover, literature & publishing, art & exhibitions, film & music, anime/manga & light novels, global leisure & live scenes, list, editor's note, next month, sourcing note. Headings come from the locale pack.

```markdown
---
issue_month: 2026-11
generated_at: 2026-12-13T13:00:00+08:00
source_articles: 187
title: {{LOCALE_PRODUCT_NAME}} | Cover title
standfirst: One-sentence introduction.
---

# {{LOCALE_PRODUCT_NAME}} | Cover title

## {{LABEL_EDITORS_NOTE}} | Headline

500–700 reference chars; one argument; 3–5 paragraphs.

## {{LABEL_COVER_STORY}} | Headline within locale budget

1,000–1,400 reference chars. Concrete scene, work detail, one central tension, one unresolved question.

## {{LABEL_LITERATURE}}

**Item headline.** 100–200 reference chars.

**Item headline.** 100–200.

## {{LABEL_ART}}

**Item headline.** 100–200.

## {{LABEL_FILM_MUSIC}}

**Item headline.** 100–180.

## {{LABEL_ANIME_LIGHT_NOVEL}}

**Item headline.** 120–200.

## {{LABEL_LEISURE_LIVE}}

**Item headline.** 120–200.

## {{LABEL_LIST}}

- **Date**: one line, 30–60 chars.
- Five to eight items.

## {{LABEL_SOURCING_NOTE}}

150–250 reference chars: what was chased, dropped, risky, title-only, single-source, genuine shortages.

## {{LABEL_NEXT_MONTH}}

- Three to five concrete dated items.
```

## 3. Reference quantities and lengths

- Editor's note: 500–700 reference characters, 3–5 paragraphs.
- Cover story: 1,000–1,400.
- Literature & publishing: 2–4 items, 100–200 each.
- Art & exhibitions: 2–4 items, 100–200 each.
- Film & music: 3–5 items, 100–180 each.
- Anime & light novels: 3–5 items, 120–200 each.
- Global leisure & live scenes: 2–4 items, 120–200 each.
- List: 5–8 items, 30–60 each.
- Editor's sourcing note: 150–250.
- Next month: 3–5 items.
- Whole issue: 4,500–6,000 reference characters. Locale pack supplies equivalents; ceilings not targets.

## 4. Markdown restrictions

The site uses a small safe renderer supporting:

- `#` to `####` headings (the first `#` may be skipped because the page already displays the title);
- `>` blockquote paragraphs;
- `-` or `*` unordered lists;
- `**bold**`, `*italic*`, `` `code` ``;
- plain paragraphs.

Not supported: tables, images, raw HTML, footnotes, nested lists, links inside headings, multi-line quote paragraphs. Therefore: no images or image URLs; use lists not tables for the list; one paragraph per small item (do not fake paragraph breaks with line breaks); no raw HTML. Embedded HTML renders as text, never executed.

## 5. Commands

```bash
# Candidates (five pools)
{{CULTURE_DIGEST_COMMAND}} --month={{ISSUE_MONTH}} --limit={{CANDIDATE_LIMIT}} --pretty

# Full summary/body for one shortlisted item
{{CULTURE_ARTICLE_COMMAND}} --id={{ARTICLE_ID}}

# Save
{{CULTURE_SAVE_COMMAND}} --file={{OUTPUT_PATH}}/{{ISSUE_MONTH}}.md --month={{ISSUE_MONTH}}

# Verify/list/show
{{CULTURE_LIST_COMMAND}}
{{CULTURE_SHOW_COMMAND}} --month={{ISSUE_MONTH}}
```

Optional: check the issue page URL returns HTTP 200 with your site check; if not 200, report error and stop.

## 6. Troubleshooting

- **Invalid month format** — use `YYYY-MM`, not `YYYY-MM-01` or localized month names.
- **Body empty** — frontmatter after `---` has no content, or fences broken.
- **`issue_month` invalid/missing** — fix frontmatter; frontmatter takes precedence over command month.
- **No issue saved for month** — not stored yet or `issue_month` mismatches query.
- **Missing table** — operator runs migrations; skill reports error and stops.
- **Pool empty** — write honestly, do not pad; re-run once with higher limit only if configured, or explain genuine shortage in sourcing note.
- **Save failure** — report error and stop; never pretend saved; never hand-edit DB.
