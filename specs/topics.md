# Topics Specification

## Purpose

Adds a slow discovery layer of cross-cutting editorial topics with multilingual keyword tagging, independent of the single-category desk model, while keeping rules inspectable and all public surfaces consistent.

## Requirements

### Requirement: Topic registry

The system SHALL define enabled topics with a stable unique slug, localized display name, optional secondary label, description, display order, and enabled state; disabled topics do not appear publicly. No topic for a disabled/opted-out desk shall surface its articles.

#### Scenario: Topic list
- **WHEN** the topic directory is opened
- **THEN** enabled topics appear in configured order with localized names, descriptions, counts, and latest eligible headline.

#### Scenario: Unknown topic
- **WHEN** a reader requests an unregistered or disabled topic slug
- **THEN** the site returns not-found rather than an empty desk.

### Requirement: Multilingual keyword tagging

New and existing articles SHALL be linked to topics by matching configured keyword rules against title and summary (and optional translated fields), supporting multiple languages/scripts present in the source registry, allowing multiple topics per article, using word-boundary matching for Latin-script abbreviations and appropriate substring rules for non-Latin scripts, and considering only enabled categories/sources.

#### Scenario: Security story across desks
- **WHEN** an article reports a data breach or ransomware incident under home, international, business, or technology
- **THEN** it is linked to the configured cybersecurity topic as well as its category.

#### Scenario: Non-Latin language source
- **WHEN** a source publishes in Japanese and the topic rules include Japanese terms
- **THEN** matching Japanese articles are tagged without requiring translation.

#### Scenario: Multiple topics
- **WHEN** an article matches keywords for more than one topic
- **THEN** it is linked to each matching topic.

#### Scenario: No match
- **WHEN** an article matches no keyword
- **THEN** it has no topic links and remains available through its category.

#### Scenario: Disabled desk excluded
- **WHEN** a historical article from a disabled category or source matches a topic keyword
- **THEN** it does not appear on any public topic surface.

### Requirement: Inspectable rules and idempotent re-tagging

Topic rules SHALL live in one inspectable seed file/table editable without touching article rows. A re-tag command SHALL rebuild links idempotently, report per-topic counts, remove links no longer matching, add newly matching links, and be re-run after category reclassification or rule changes.

#### Scenario: Rule inspection
- **WHEN** an editor inspects the topic rule file
- **THEN** each topic's keywords are visible in one place.

#### Scenario: Repeat re-tag
- **WHEN** the re-tag command runs twice with unchanged rules
- **THEN** the second run produces the same links and counts without duplicates.

#### Scenario: Rule update
- **WHEN** a keyword is added or removed and re-tagging runs
- **THEN** articles are re-evaluated, gaining or losing the topic accordingly.

### Requirement: Topic public surfaces

The system SHALL provide a topic directory, topic desk with time filters and pagination/empty state, front-page topic block that collapses topics without eligible stories, and article-page topic links that are omitted when none exist. Topic surfaces SHALL update after re-tag/reclassification.

#### Scenario: Front-page block sparse
- **WHEN** a topic has no eligible story
- **THEN** no empty card or heading is rendered for it.

#### Scenario: Article links
- **WHEN** a tagged article is opened
- **THEN** its assigned topics appear as links to their desks; untagged articles omit the topic row.

#### Scenario: Surface agreement
- **WHEN** a topic rule or article category changes and re-tagging runs
- **THEN** directory counts, desk listings, front-page block, and article links all reflect the new state.

### Requirement: Topic rule maintenance support

The system SHALL support inspecting per-topic counts and sampling tagged articles for precision/recall review so ambiguous keywords can be tightened and missing language variants added.

#### Scenario: False-positive review
- **WHEN** an editor samples articles linked to a topic
- **THEN** each shows which rule matched and the stored article, supporting rule refinement without hand-editing link rows.

### Requirement: Editorial promotion hygiene

Topics SHALL be used for enduring cross-cutting interests, not transient hashtags; empty topics SHALL be merged, demoted, or explained rather than left as broken permanent desks.

#### Scenario: Empty topic
- **WHEN** a topic desk has no eligible stories
- **THEN** it shows an empty state rather than a broken layout, and the publisher is prompted to reconsider the topic.
