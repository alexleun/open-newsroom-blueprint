# Classification Specification

## Purpose

Assigns each article to the category its subject actually belongs to, instead of blindly inheriting the source feed's default category, using an AI-first cascade with deterministic fallback, audit metadata, caching, budgets, and an evaluation gate.

## Requirements

### Requirement: Three-tier classification cascade

For each new or updated article the system SHALL assign a category in this order: (1) decision model choice answer over configured categories using title and feed summary only when the call succeeds and meets `confidence_min`; (2) keyword rule classifier if the model is unavailable, over budget, rate-limited, times out, or invalid/low-confidence; (3) source default category otherwise. Fallback due to unavailability/budget SHALL mark the article `pending_ai` for later retry.

#### Scenario: Revenue story in a technology feed
- **WHEN** a technology feed publishes a company revenue or share-price story
- **THEN** the article is assigned to business, not technology.

#### Scenario: Entertainment story in a general feed
- **WHEN** a general feed publishes a celebrity, film, or music story
- **THEN** the article is assigned to entertainment, not the home desk.

#### Scenario: Foreign politics in a regional feed
- **WHEN** a regional/cross-border feed publishes a foreign election or conflict story
- **THEN** the article is assigned to international, not regional.

#### Scenario: Specialist article without strong keywords
- **WHEN** a specialist source publishes an article with no strong rule match and the model is unavailable
- **THEN** the article keeps the source's default category and is marked pending for AI retry.

### Requirement: Criteria are subject-based, versioned, and inspectable

Category criteria SHALL live in a versioned criteria file that describes the main subject of each category (not the source) and includes boundary clarifications for observed confusions; changing criteria or model SHALL require re-running the evaluation gate before re-enabling.

#### Scenario: Criteria review
- **WHEN** an editor inspects the criteria file
- **THEN** each category's subject definition and boundary notes are visible in one place with a version identifier.

### Requirement: Deterministic keyword fallback

Keyword rules SHALL live in one inspectable seed file/table, support the languages of the source registry with weighted strong/weak signals, require a strong match to reclassify away from source default, and break ties by a fixed category priority independent of feed/DB order.

#### Scenario: Tie between sport and international
- **WHEN** a sports story also strongly mentions a foreign country
- **THEN** the configured priority (e.g., sport) wins deterministically.

#### Scenario: Repeat classification
- **WHEN** the same article is classified twice with unchanged rules
- **THEN** it receives the same category both times.

#### Scenario: Classifier unavailable
- **WHEN** category rules cannot be read
- **THEN** ingestion still stores the article under source default.

### Requirement: Audit metadata and caching

The system SHALL store category, method (`ai|rules|default`), model, confidence, probabilities (if returned), input hash, classified timestamp, and pending flag; it SHALL reclassify only when input hash, model, criteria version changes, or operator forces it, so unchanged articles produce zero model calls and stable categories.

#### Scenario: Unchanged rerun
- **WHEN** classification runs again with unchanged title/summary/model/criteria
- **THEN** no model call is made and the stored category/method remain unchanged.

#### Scenario: Changed summary
- **WHEN** an article's title or summary changes
- **THEN** its input hash changes and it is eligible for reclassification.

### Requirement: Existing-content reclassification and surface agreement

A reclassify command SHALL support dry-run and apply, be idempotent, report changed counts and per-category counts, and trigger topic re-tagging. After reclassification, category desks, front-page sections, rolling filters, archive counts/filters, search filters, RSS categories, topic surfaces, and direct article pages SHALL use the new stored category consistently.

#### Scenario: Dry run
- **WHEN** reclassification runs in dry-run mode
- **THEN** it reports proposed changes without updating articles.

#### Scenario: Apply then repeat
- **WHEN** reclassification runs in apply mode and then again with unchanged inputs
- **THEN** the first reports changes and the second changes zero articles.

#### Scenario: Desk agreement
- **WHEN** an article moves from technology to business
- **THEN** it disappears from the technology desk and appears on the business desk across all surfaces.

### Requirement: Budgets, failure handling, and credentials

AI classification SHALL use a per-feature call ledger with configurable hourly/daily limits, batching (20–40 items/request), per-request timeout, bounded retries only for transient errors, rate-limit/backoff handling, auth pause, circuit breaker, throttled resumable backfill with a daily reserve for ingestion, and key loading from outside the repo/public root. It SHALL NOT send full bodies, reader data, or secrets.

#### Scenario: Rate limited
- **WHEN** the provider returns HTTP 429
- **THEN** calls pause/back off and remaining articles use fallback and stay queued; ingestion is not blocked.

#### Scenario: Budget exhausted
- **WHEN** hourly or daily call budget is reached
- **THEN** remaining articles use fallback and stay `pending_ai` until a later run.

#### Scenario: Auth failure
- **WHEN** the provider returns 401/402/403
- **THEN** AI classification pauses until configuration is fixed while ingestion continues on fallback.

### Requirement: Evaluation gate before enablement

AI classification SHALL remain disabled until a recorded evaluation passes: a labelled set of at least 150 real articles including boundary scenarios; labels proposed by a model different from the tested decision model and reviewed by an editor on all rule disagreements plus at least 50 random agreements; ground truth recorded; AI agreement with ground truth ≥ 85% and higher than rules; a threshold sweep with a documented choice of `confidence_min`; confusion matrix, token use, latency, failures, and limitations recorded. The gate SHALL be re-run after any model or criteria change.

#### Scenario: Gate passes
- **WHEN** evaluation reports AI agreement ≥ 85%, above rules, with labels reviewed and limitations documented
- **THEN** the feature may be enabled in configuration.

#### Scenario: Gate fails
- **WHEN** AI agreement is below 85% or not better than rules
- **THEN** AI classification stays disabled, rules/source fallback remain active, and criteria or labelling are revised and re-evaluated.

#### Scenario: Model or criteria change
- **WHEN** the configured model or criteria version changes
- **THEN** the gate is re-run before the new configuration is trusted.
