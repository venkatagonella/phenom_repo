# AE Trigger Migration – <Trigger label> – <YYYY-MM-DD>

**Trigger:** <UI label> (`<fieldId>`) · **Prepared by:** <PM> with the Product OS `ae-trigger-migration` skill · **Status:** Draft for team review

> Code-reading assessment. Validate with the owning teams; effort ranges are not scoping estimates. Internal only.

## 1. Summary

- **Verdict:** <Ready to register / Small gaps in the producer / Domain event missing>
- **Raised today by:** <services>
- **Domain event:** <EVENT_KEY on topic X, or "none">
- **Biggest gaps:** <one line>
- **Effort:** <total range, teams involved>

## 2. How the trigger works today (CRM Automations)

| Service (branch) | Paths that reach it | SDK version | Topic(s) | Gate | Notes |
|---|---|---|---|---|---|
| | | | | Active recipe only | |

Payload (legacy):

```json
{ }
```

## 3. Target event for the Automation Engine

| Item | Today | Expected |
|---|---|---|
| Event key | | |
| Topic / transport | | `cep.ingestion.domain-events` via LightSaber `/batch-data` |
| Envelope | | Unified domain event spec <1.0 / 2.0> |
| Identifiers | | |
| Actor / origin | | Distinguishes user, automation, API |

## 4. Gaps

| # | Gap | Evidence | Owner team | Confidence |
|---|---|---|---|---|
| 1 | | `<repo>/<path>:<line>` (<branch>) | | |

## 5. What the Automation Engine registers

- **Entity:** <name, static / dynamic, lookup APIs>
- **Event:** `topicName` <>, `eventCriteria` <>, `tenantIdPath` <>, `entityIdPath` <>, dependencies <>
- **Trigger:** filters <>, scope <>

## 6. Draft stories

### Story 1 – <Prefix> – BE – <Outcome>

| Field | Proposed value |
|---|---|
| Product Experience : Product | |
| Priority | P2 |
| Initiative Type | <proposal> (confirm) |
| Fix Version | Backlog |
| UX Required | No |
| Parent Epic | <key or TBD> |

**User Story:**
As a <type of user>, I want <goal> so that <reason>.

**Background / Context:**
<context>. This is part of <Epic title + key, or TBD>.

**Acceptance Criteria:**

**Scenario 1: <name>**
- Given <precondition>
- When <action>
- Then <expected result>

**Scenario 2: <name>**
- Given
- When
- Then

**Scenario 3: <name>**
- Given
- When
- Then

**Out of Scope:**
<what this story does not cover>

**Technical Notes:**
- <code paths, topics, payload fields>

**Open Questions:**

| Question | Owner | Status |
|---|---|---|
| | | Open |

<!-- Repeat for each team: producing pod, AE, CRM Automations -->

## 7. Open questions across teams

| # | Question | Owner team | Blocks |
|---|---|---|---|
| 1 | | | |

## 8. Effort (rough)

| Team | Work | Size |
|---|---|---|
| | | |

## 9. Sources

| Repo | Branch / commit | Date |
|---|---|---|
| | | |

Confluence / Jira: <links>
