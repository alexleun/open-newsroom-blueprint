# Editorial Products Specification

## Purpose

Publishes the editorial layer as first-class products — a daily edition, a weekly science edition, and a monthly global culture magazine — with cheap fresh-session digests, portable Markdown sources, stored safe HTML, idempotent upserts, explicit editorial-scope boundaries, and an index/detail/archive reading experience.

## Requirements

### Requirement: Daily digest command

The system SHALL provide a read-only digest command printing compact JSON for an edition date containing the date, total eligible candidates, and up to a configurable limit per enabled category, excluding opted-out desks. Each story SHALL include publisher, time, original title and summary (preferring original; translated fields additively where available), language, translation quality, and URL. Options SHALL support a wider limit for editorial runs, a specific date, human-readable pretty output, and defaults that keep a fresh session cheap.

#### Scenario: Normal run
- **WHEN** the editor runs the digest command without arguments
- **THEN** it prints JSON for today in the edition timezone with the default per-category limit.

#### Scenario: Wider pool
- **WHEN** the editor runs with the widened limit
- **THEN** each category contains up to that many candidates for selection.

#### Scenario: Specific date
- **WHEN** the editor passes a date
- **THEN** the JSON describes that date, not today.

#### Scenario: Token control
- **WHEN** a smaller limit is passed
- **THEN** each category contains at most that limit.

### Requirement: Daily edition structure and editorial workflow

The daily editorial workflow SHALL read all candidates, triage duplicates/empty/garbled/PR/opinion/single-source/title-only items, cluster events, score on reach/consequence/irreversibility/global significance, state one central judgment, and produce a lead, 4–6 must-reads, a one-argument leader, 12–22 briefs, a trade-offs note, and 3 watch items (ranges configurable) in the configured locale pack language. It SHALL read the previous edition before selection, exclude opted-out desks, never mention tooling in copy, never invent facts, and stop on save failure.

#### Scenario: Single lead and thesis
- **WHEN** an edition is drafted
- **THEN** it contains one lead supporting the stated central judgment; a must-read without a judgment is rewritten or demoted.

#### Scenario: Cross-day fatigue
- **WHEN** yesterday's lead is the same cluster and today has no material new facts/escalation
- **THEN** the item is demoted and a different lead is chosen.

#### Scenario: Anti-template
- **WHEN** today's opening, sentence pattern, or paragraph function matches yesterday's
- **THEN** it is rewritten before saving.

#### Scenario: Opted-out desk
- **WHEN** a candidate belongs to a configured opted-out desk
- **THEN** it does not appear in the edition.

### Requirement: Summary persistence and safe rendering

The system SHALL store one edition per edition key (date, issue date, month) with Markdown source, generated safe HTML, title, article count, and generation time; saving the same key again SHALL upsert rather than duplicate. The renderer SHALL support a fixed safe subset (headings, blockquotes, bold/emphasis, inline code, unordered lists, paragraphs) and SHALL display embedded raw HTML/scripts as text rather than executing them. Saved HTML SHALL be served from storage; raw Markdown SHALL NOT be exposed; missing HTML may be rendered safely on demand.

#### Scenario: First save
- **WHEN** a valid edition Markdown file is saved
- **THEN** a row is created and appears on the site.

#### Scenario: Re-save
- **WHEN** the same key is saved again after edits
- **THEN** the existing row is updated and no second row is created.

#### Scenario: Invalid input
- **WHEN** the date/key is invalid, the file is missing, or the body is empty
- **THEN** the command reports an error, exits non-zero, and writes nothing.

#### Scenario: Embedded HTML
- **WHEN** Markdown contains a script tag or raw HTML
- **THEN** it renders as text/escaped and is not executed.

### Requirement: Science weekly product

The system SHALL provide a science weekly digest for a Saturday issue date in the edition timezone with configured pools and a save/verify path; the weekly edition SHALL review the past seven days across configured science domains with a standfirst, leader, weekly lead, domain sections, trade-offs note, and next-week items, excluding opted-out desks and treating non-research service/policy stories per edition rules. It SHALL flag major single-source findings in trade-offs and label scholar opinion.

#### Scenario: Issue date rule
- **WHEN** the issue date argument is not a Saturday
- **THEN** the workflow uses the nearest Saturday or valid supplied Saturday date and records the issue date accordingly.

#### Scenario: Thin week
- **WHEN** few science candidates exist
- **THEN** the edition is shortened honestly rather than padded with PR or unrelated stories.

### Requirement: Culture monthly magazine

The system SHALL store one culture-magazine issue per completed calendar month (`YYYY-MM`) with issue month, reporting period, title, standfirst, Markdown source, rendered HTML, candidate count, and generation time; re-saving the month replaces it. A culture digest SHALL provide five configured culture/leisure/entertainment/anime pools drawn only from specialist sources, excluding government/general hard-news/business/sport feeds. The magazine SHALL follow a magazine structure (editor's note, cover story, literature & publishing, art & exhibitions, film & music, anime/manga/light novels, global leisure & live scenes, dated list, sourcing note, next month), exclude government/politics/policy/hard news/sport entirely, use global cover tests, keep at least half of items outside the home region (configurable default), and not review unseen works or treat PR/gossip as news.

#### Scenario: Completed month only
- **WHEN** the monthly issue is generated in month M
- **THEN** it uses the most recent completed month as issue key unless an explicit completed month is supplied.

#### Scenario: Government story excluded
- **WHEN** a candidate concerns government, politics, policy, legislation, elections, officials' speeches, fares, regulation, tenders, immigration, welfare, courts, crime, or sport
- **THEN** it is excluded from every culture pool and the issue.

#### Scenario: Global cover
- **WHEN** the cover is chosen
- **THEN** it passes cross-range, concrete work/person, tension, and next-question tests; a home-city story leads only on merit.

#### Scenario: Unseen work
- **WHEN** a work has only release/marketing material
- **THEN** the magazine may report release facts but SHALL NOT publish a review/quality judgment.

#### Scenario: Re-save month
- **WHEN** an issue for a month with an existing row is saved again
- **THEN** the row is replaced and the archive still contains one issue for that month.

#### Scenario: Magazine not daily skeleton
- **WHEN** an issue is drafted with lead/must-reads/briefs/leader daily skeleton
- **THEN** it is rejected and restructured as a magazine.

### Requirement: Product index and detail pages

The site SHALL provide newest-first product index pages with key, title, excerpt, count and detail pages with title, key, count, generation time, rendered body, and adjacent-key links, plus empty states. Issue pages MAY show a grouped related-reports list linking candidate reports to stored articles and publishers. The latest culture issue and other products SHALL be surfaced on the front page/navigation per config; stored HTML only, never raw Markdown.

#### Scenario: Detail page from storage
- **WHEN** a reader opens a product detail page
- **THEN** the page renders the stored safe HTML with its metadata and adjacent links.

#### Scenario: Unknown key
- **WHEN** a reader requests a key with no stored issue
- **THEN** the site returns not-found.
