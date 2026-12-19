# Reader Specification

## Purpose

Presents the stored edition as a language-native, locale-configured broadsheet across daily, rolling, category, topic, archive, search, product, photo, and source-discovery reading modes, with clear attribution, honest language handling, responsive/print layouts, and robust fallbacks.

## Requirements

### Requirement: Front page composition

The front page SHALL present, in configured order, masthead metadata (localized), ticker, lead with side stories, international before home, active category sections, slow-product teasers (latest culture issue, latest photo album), photo block only from latest published album, right rail (weather optional, latest 24h, archive index, newsroom note), and footer. It SHALL draw fast sections from the last 24 hours and collapse sections with no eligible content without leaving empty headings/gaps.

#### Scenario: Full edition
- **WHEN** eligible stories exist for each section
- **THEN** every active section renders in the defined order with its stories.

#### Scenario: Sparse edition
- **WHEN** a section has no eligible story
- **THEN** it is omitted without heading, rule, or blank gap.

#### Scenario: Older story excluded
- **WHEN** the only story in a category is older than 24 hours
- **THEN** it does not appear on the front page.

#### Scenario: Global hierarchy
- **WHEN** both international and home stories are available
- **THEN** international appears before home and neither is treated as the automatic centre.

#### Scenario: Photo block fallback
- **WHEN** no photo album is published (including drafts only)
- **THEN** the photo block is omitted and does not fall back to unfiltered feed images.

### Requirement: Masthead, navigation, ticker

The front page SHALL show masthead publication name/date/edition metadata in the locale pack language, navigation of enabled categories/products with active state, and a latest-headline ticker that is the only continuous animation and respects reduced-motion preference.

#### Scenario: Active navigation
- **WHEN** a reader is on a category or product page
- **THEN** that item is marked active in navigation.

#### Scenario: Reduced motion
- **WHEN** the reader's system requests reduced motion
- **THEN** the ticker does not animate continuously while headlines remain reachable.

### Requirement: Rolling 24h page

The rolling page SHALL list eligible stories from the last 24 hours grouped by publication hour newest first with time, category, publisher, headline, summary, source link, and thumbnail; show last-update time in edition timezone, category filters, and an empty state route to archive.

#### Scenario: Grouped by hour
- **WHEN** stories from several hours are listed
- **THEN** groups appear descending by hour and descending within each group.

#### Scenario: Empty window
- **WHEN** no story falls in the last 24 hours
- **THEN** an empty state with archive link is shown.

### Requirement: Category and topic desks

Each enabled category SHALL have a desk with 24h/7d/all filters, count, and pagination without repeats. Topic desks and directory SHALL follow the topics spec. Disabled/unregistered slugs return not-found.

#### Scenario: Time filter
- **WHEN** the seven-day filter is selected
- **THEN** only stories in that category within seven days are listed.

#### Scenario: Pagination
- **WHEN** a category has more stories than one page
- **THEN** next page continues the same filter/ordering without repeating previous items.

### Requirement: Article page

The article page SHALL show breadcrumb, category/publisher kicker, headline, summary, publisher and time in edition timezone, reading time, language badge, topic tags, hero image with caption/credit where available, body, translation notice and original title when translated, copyright/publisher note, source box with prominent original link, related stories, and archive link for the publication date. Unknown/disabled article IDs return not-found with route back.

#### Scenario: Standard article
- **WHEN** a reader opens a stored article
- **THEN** the page shows headline, summary, publisher, edition-time publication time, and a working original-source link.

#### Scenario: Missing image
- **WHEN** an article has no usable image
- **THEN** the page shows a designed placeholder rather than a broken image or empty rectangle.

#### Scenario: Related stories
- **WHEN** related stories exist
- **THEN** they come from the same category or topic layer with publisher attribution.

### Requirement: Language badges and translation disclosure

Native edition-language stories SHALL show no badge; converted script stories SHALL show the locale pack's converted badge/notice; translated stories SHALL show the translated badge, machine-translation notice, and original title, plus multi-hop warning where applicable; untranslated stories SHALL show the source-language badge, pending notice, and original title. The translated badge SHALL NOT appear when no successful translation exists.

#### Scenario: Pending article
- **WHEN** an English/Japanese article has no successful translation
- **THEN** it shows its language badge, original text/title, and pending notice, not the translated badge.

#### Scenario: Converted story
- **WHEN** a simplified-script story is displayed after conversion
- **THEN** it shows the converted badge and converted text with original retained.

### Requirement: Archive and search

The archive SHALL provide a month index with per-day counts, a day view with previous/next day navigation and category filter, and rows showing date, headline, category, publisher. Search SHALL accept keyword, optional category, and date range, match titles/summaries/bodies/translations as available, escape wildcards/safely, show count, highlighting, pagination, and empty state.

#### Scenario: Day counts and navigation
- **WHEN** a reader opens the archive for a month
- **THEN** each day with stories shows its count and previous/next links reach adjacent days.

#### Scenario: Search no results
- **WHEN** a search matches nothing
- **THEN** the page states no stories found and offers a route back to the latest edition.

#### Scenario: Combined filters
- **WHEN** keyword, category, and date range are supplied
- **THEN** every returned story satisfies all conditions.

### Requirement: Source directory and about

The source directory SHALL group enabled publishers by region with counts, region filters including each first-class region, and cards with name, region, language, default category, stored article count, last update, publisher link, and feed link; disabled sources are omitted. The about page SHALL state concept, source policy, language policy, technical note, and copyright.

#### Scenario: Region grouping
- **WHEN** the directory opens
- **THEN** enabled sources appear under their regions with a count per region.

#### Scenario: Disabled source omitted
- **WHEN** a source is disabled
- **THEN** it does not appear in the public directory.

### Requirement: RSS, freshness endpoint, weather rail

The site SHALL provide a valid RSS feed of latest stories with publisher attribution, a lightweight endpoint so an open page can offer a dismissible new-stories banner without permanently covering content, and an optional weather rail for the edition city that collapses quietly on failure.

#### Scenario: RSS validity
- **WHEN** a feed reader requests RSS
- **THEN** it receives well-formed XML with latest stories linking to articles and naming publishers.

#### Scenario: Weather unavailable
- **WHEN** the weather source cannot be reached
- **THEN** the module is omitted or shows a quiet unavailable state without affecting the page.

### Requirement: Responsive, print, and image treatment

The site SHALL render without page-level horizontal scrolling or overlapping content at phone widths; images SHALL use fixed aspect ratios and be cropped not stretched; print output SHALL remove navigation and rail while keeping the article, title, publisher, and date.

#### Scenario: Phone width
- **WHEN** the site is viewed at a narrow phone width
- **THEN** no page-level horizontal scrollbar or overlapping text/image block appears.

#### Scenario: Printable article
- **WHEN** an article is printed
- **THEN** navigation and rail are absent while article/title/publisher/date remain.

#### Scenario: Image ratio
- **WHEN** an image has an unexpected aspect ratio
- **THEN** it is cropped to the slot ratio, not stretched.

### Requirement: Publisher attribution and copyright notice

Every story presentation (cards, rail, rolling, archive, search, article, RSS, product related lists, albums) SHALL name the original publisher and expose a working original link on the article page; the site SHALL NOT imply it is the official site of any publisher.

#### Scenario: Card attribution
- **WHEN** a story is shown as a card, row, rail item, or search result
- **THEN** its publisher name is visible or available to assistive technology.

#### Scenario: Original link
- **WHEN** a reader wants the full story
- **THEN** the article page provides a prominent working link to the publisher's original page.
