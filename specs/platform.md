# Platform Specification

## Purpose

Establishes an isolated deployment, a strict configuration/secrets boundary, a durable schema with ordered migrations, inspectable category/source registries, a locale pack system, and consistent time handling so the edition can run safely alongside other projects in any language and region.

## Requirements

### Requirement: Isolated deployment

The system SHALL be served from its own application directory under its own URL path, with only a public directory web-reachable, without modifying any existing virtual host, document root, database, or application directory on the host.

#### Scenario: Existing sites remain unchanged
- **WHEN** the newspaper is deployed next to other projects
- **THEN** requests to those other projects behave exactly as before.

#### Scenario: Dedicated path
- **WHEN** a reader requests the configured base path
- **THEN** the front page is returned.

#### Scenario: Internal files not public
- **WHEN** a request targets configuration, application, storage, logs, seeds, or local models below the application root
- **THEN** the server refuses to return their contents.

#### Scenario: Guard fallback
- **WHEN** the site alias fragment is disabled
- **THEN** the physical application tree is still denied rather than exposed.

### Requirement: Configuration and secrets boundary

Database credentials, API keys, bot tokens, and environment-specific settings SHALL live outside the publicly served directory and outside version control; the application SHALL fail with a generic non-sensitive error page when configuration or database access is missing.

#### Scenario: Missing config or database
- **WHEN** configuration is absent/unreadable or the database is unreachable
- **THEN** the site returns a generic service-unavailable response and records the cause in a private log without SQL, credentials, or stack traces.

#### Scenario: Credentials not stored elsewhere
- **WHEN** AI, translation, or delivery features run
- **THEN** secrets are read from environment/external config and never written to the database, logs, prompts, or pages.

### Requirement: Ordered migrations and idempotent seeds

Schema changes SHALL be applied through numbered migrations recorded in a ledger; re-running migrations SHALL be a no-op. Seeding SHALL update descriptive fields while preserving editorial state and SHALL insert missing settings only.

#### Scenario: First deployment
- **WHEN** migrations and seeds run on an empty provisioned database
- **THEN** all required tables, registries, and settings exist and the ledger records applied versions.

#### Scenario: Repeat migration
- **WHEN** migrations run again with no new versions
- **THEN** nothing is dropped or duplicated and the command reports the schema is current.

#### Scenario: Re-seed preserves state
- **WHEN** seeds run again after an editor disables a source
- **THEN** descriptive fields update but the source stays disabled and existing settings are not overwritten.

### Requirement: Category and source registries

The system SHALL keep enabled desks and publishers in registries with stable slugs, localized labels, display order, and all fields needed for fetching, classification fallback, and public directory (source name, website, feed link, language, default desk, region, weight, enabled, translate, health).

#### Scenario: Navigation from registry
- **WHEN** navigation, desks, or filters render
- **THEN** they read the category registry rather than a hard-coded list.

#### Scenario: Unknown category
- **WHEN** a reader requests an unregistered category
- **THEN** the site returns not-found rather than an empty desk.

#### Scenario: Disabled source hidden
- **WHEN** a source is disabled
- **THEN** it is not fetched and does not appear in the public directory; its links on existing stories remain intact.

#### Scenario: Stable source identity
- **WHEN** display name, feed URL, or weight changes
- **THEN** the slug and existing attached articles remain unchanged.

### Requirement: Locale pack registry

The system SHALL configure the primary language, locale, display direction, labels, length budgets, formatting, banned phrases, vocabulary, translation notices, and badges from a versioned locale pack rather than hard-coding any language or region.

#### Scenario: Edition language
- **WHEN** the edition runs with a locale pack for language X
- **THEN** published copy and reader labels use language X and its conventions even if skill instructions are in another language.

#### Scenario: Missing locale field
- **WHEN** a required label, budget, or notice is absent from the pack
- **THEN** the workflow reports/asks rather than silently substituting another region's conventions.

### Requirement: Runtime prerequisites

The deployment SHALL verify database access, HTTP retrieval, multibyte text handling, XML parsing, image processing (if images are cached), script conversion/translation runtimes (if enabled), and storage writability before ingestion or rendering depends on them.

#### Scenario: Prerequisite check passes
- **WHEN** the smoke check runs on a correctly provisioned host
- **THEN** it reports each required capability as available.

#### Scenario: Prerequisite missing
- **WHEN** a required capability is unavailable
- **THEN** the check reports it and the system does not silently produce corrupted text or empty pages.

### Requirement: Consistent time handling

The system SHALL store timestamps in UTC and present reader-facing times, day boundaries, edition keys, and schedule windows in the configured edition timezone.

#### Scenario: Display time
- **WHEN** an article is shown to a reader
- **THEN** its displayed time is in the edition timezone and ordering/24h windows use the same basis everywhere.
