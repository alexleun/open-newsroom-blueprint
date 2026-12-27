# DECISIONS.md (adopter template)

Copy this file to the root of your newspaper project and keep it current. Any agent session must read it before changing anything, and update it as decisions are made or overturned. Never put secrets here — point to where they live.

## Project facts

- Edition name / reader:
- Home dateline / timezone:
- Primary language / locale pack path:
- Host / runtime / database:
- App directory / URL path / service user:
- Secret source (path or manager, never the value):
- Editorial source directory (Markdown/JSON originals):
- Backup location / last restore test:

## Decisions

| ID | Date | Gap or question | Decision (testable) | Authority / default used | Alternatives rejected | Reversible? | Recorded in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-001 | | | | | | | |
| D-002 | | | | | | | |

## Open questions for the human

| ID | Question | Default applied meanwhile | Answer / date |
| --- | --- | --- | --- |
| Q-001 | | | |

## Phase status

- [ ] Phase 0 — edition config, locale pack, source registry, decision log started
- [ ] Phase 1 — thin vertical slice (ingest → store → digest → save → reader page)
- [ ] Phase 2 — manual editorial desk (3 consecutive reviewed editions)
- [ ] Phase 3 — slow layer (topics, science weekly, culture monthly, photo albums as chosen)
- [ ] Phase 4 — automation with gates (generation timer, dispatch + missed-delivery check, backfill, AI gates)
- [ ] Phase 5 — hardening (backup restore tested, rollback tested, monitoring, handover)

## Verification log

Record the command, date, result, and artifact path for each phase exit check. Never record a check you did not run.

| Date | Phase | Check / command | Result | Artifact / output path |
| --- | --- | --- | --- | --- |
| | | | | |
