# Automation and Delivery Specification

## Purpose

Runs the edition on the reader's home rhythm, generates editions non-interactively only after manual validation, delivers full editions with deduplication and safe failure semantics, and keeps AI/backfill automation bounded and observable.

## Requirements

### Requirement: Schedule gate

A schedule gate SHALL decide whether a timer tick may fetch or generate based on the configured edition timezone, weekday/weekend, holiday calendar with local overrides, and allowed windows; it SHALL log every skip with a reason and allow manual commands to bypass the gate.

#### Scenario: Gate refuses
- **WHEN** a tick falls outside allowed windows
- **THEN** the gate exits without fetching and records the reason.

#### Scenario: Manual bypass
- **WHEN** an operator runs the manual fetch command
- **THEN** the gate is not consulted and the fetch runs.

#### Scenario: Holiday
- **WHEN** the date is a configured public holiday (calendar or override)
- **THEN** the weekend/holiday schedule is used.

### Requirement: Persistent catch-up

A missed scheduled run SHALL be caught up after boot only when the current time is inside an allowed window; otherwise it is skipped. Timer jitter SHALL be absorbed by a small randomized delay within windows.

#### Scenario: Weekend boot
- **WHEN** the host boots inside an allowed weekend window after a missed run
- **THEN** the catch-up fetch is allowed.

#### Scenario: Weekday boot outside window
- **WHEN** the host boots at a weekday time outside the allowed window after a missed run
- **THEN** the catch-up fetch is skipped.

### Requirement: Non-interactive editorial generation

An automation job SHALL generate an edition via a configured agent/editorial skill with a lock, fixed edition key computation in the edition timezone, timeout, and a prompt that loads the skill, runs the digest once, writes the output file, saves, verifies, and replies briefly. If the output already exists and saves successfully, the job SHALL skip; if it exists but cannot be saved, it SHALL move it to a timestamped bad copy, report, and regenerate. The job SHALL fail non-zero if the agent produces no file or save/verify fails.

#### Scenario: Already generated
- **WHEN** the edition file exists and saves successfully
- **THEN** the job skips without calling the agent.

#### Scenario: Corrupt existing file
- **WHEN** the existing file fails to save
- **THEN** the job moves it aside to a bad copy, regenerates, saves, and verifies.

#### Scenario: Agent timeout or empty output
- **WHEN** the agent times out or writes no file
- **THEN** the job exits non-zero and does not mark the edition published.

### Requirement: Delivery push with full text

An editorial delivery job SHALL push the latest stored edition of a product to the configured channel on a schedule, sending the full edition by default: first message with product name, edition title, date, standfirst/quote, and edition link; body split at paragraph boundaries under the channel's safe message limit into numbered messages; final message repeating the link. A `--short` mode SHALL send only header plus excerpt preview. The base URL SHALL be configurable without changing message logic.

#### Scenario: Full text delivered
- **WHEN** an edition is pushed without short mode
- **THEN** every section of the body is delivered in reading order with numbered parts.

#### Scenario: Long edition split
- **WHEN** the body exceeds the safe message size
- **THEN** it is split at paragraph boundaries and the last message carries the link.

#### Scenario: Short preview
- **WHEN** short mode is used
- **THEN** only header and short excerpt are sent.

#### Scenario: Configurable base URL
- **WHEN** the host/URL changes
- **THEN** the default link base can be updated by configuration/option without editing message code.

### Requirement: Deduplication and safe modes

The push job SHALL record the last successfully pushed edition key per product in private state and skip the same key on later scheduled runs; `--force` re-pushes; `--test` sends a clearly marked test without recording; `--dry-run` prints formatted messages/count/URL without sending.

#### Scenario: Same edition skipped
- **WHEN** the timer runs and the latest edition key was already pushed
- **THEN** no message is sent and the command exits successfully.

#### Scenario: Test mode
- **WHEN** `--test` is used
- **THEN** a marked test message is sent and dedupe state is unchanged.

#### Scenario: Dry run
- **WHEN** `--dry-run` is used
- **THEN** formatted messages, count, and URL are printed and no network request is made.

#### Scenario: Forced re-push
- **WHEN** `--force` is used
- **THEN** the current edition is sent even if recorded.

### Requirement: Push failure semantics and credentials

The push job SHALL record an edition as pushed only after every message is accepted by the channel; a failed request exits non-zero, leaves state unchanged so the edition remains eligible, and is visible in logs. Missing credentials or edition file SHALL fail before sending. Credentials SHALL be read from outside repo/webroot and not copied/logged or shared with an interactive bot.

#### Scenario: Partial send failure
- **WHEN** some messages are accepted and a later one fails
- **THEN** the edition is not recorded as pushed, the command exits non-zero, and the failure is logged.

#### Scenario: Missing credentials
- **WHEN** token/chat id is unreadable or missing
- **THEN** the job fails before making any request.

### Requirement: Classification backfill automation

Historical fallback-classified articles SHALL be drained by a throttled, resumable automation with its own call cap per run, a reserve of daily calls for normal ingestion, oldest-first selection, and a status command showing remaining rows and usage; stopping budget/pausing leaves rows eligible for later.

#### Scenario: Backfill run capped
- **WHEN** the backfill timer runs
- **THEN** it processes at most the configured calls/items and does not consume the reserve needed for ingestion.

#### Scenario: Status
- **WHEN** an operator requests backfill status
- **THEN** it reports remaining fallback count, date range, method mix, pending rows, and daily call usage.

### Requirement: Tests, smoke checks, and operability

The system SHALL provide fixture tests for parser/normalisation/conversion/topic matching/classification/Markdown safety/extractor, a smoke check for prerequisites/database/seeds/tables/public routes, and a feed audit; scheduled jobs SHALL log outcomes/failures for inspection.

#### Scenario: Smoke failure
- **WHEN** a required prerequisite, table, or public route fails
- **THEN** the smoke check reports the failure and exits non-zero.

#### Scenario: Timer run visible
- **WHEN** a scheduled job completes or fails
- **THEN** its output is recorded in the service journal/log for inspection.
