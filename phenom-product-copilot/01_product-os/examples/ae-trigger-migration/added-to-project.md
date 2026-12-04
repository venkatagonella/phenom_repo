# AE Trigger Migration – Added to Project – 2026-11-26

**Trigger:** Added to Project (`assignedToProject`) · **Prepared by:** Automation Engine PM with the Product OS `ae-trigger-migration` skill · **Status:** Draft for team review

> Code-reading assessment. Validate with the owning teams; effort ranges are not scoping estimates. Internal only.

## 1. Summary

- **Verdict:** Small gaps in the producer. A domain event `CANDIDATE_ADDED_TO_PROJECT` already exists in the projects backend but is not on the standard topic, misses two add paths and carries no actor.
- **Raised today by:** `crm-projects-workflows-api` (all main add paths) and `candidates-microservice` (AI sourcing, create new lead).
- **Domain event:** `CANDIDATE_ADDED_TO_PROJECT` on `crm-core.crm-projects-workflows-api.crm-project-events` (since 2026-07).
- **Biggest gaps:** wrong topic and transport; two add paths without the event; no way to tell an automation-caused add from a recruiter add.
- **Effort:** CRM Core S–M (4–7 dev days + QA), AE S (2–4 days, +3–5 if a PROJECT lookup entity is needed), CEP ticket, migration size unknown.

## 2. How the trigger works today (CRM Automations)

| Service (branch) | Paths that reach it | SDK version | Topic(s) | Gate | Notes |
|---|---|---|---|---|---|
| `crm-projects-workflows-api` (`release`) | `POST /assignCandidatesToProject`, `POST /projects/candidates/:projectId`, `POST /i/automation/assignCandidatesToProject`, open API, bulk Kafka (`AddToProjectBatchKafkaProcessor`), Temporal `AssignCandidatesToProjectActionActivityImpl` → `ProjectsService.assignCandidatesToProject` | `crm-event-producer` 7.1.1 | `cp_temporal_automation_online_trigger`; `cp_temporal_automation_trigger` when `requestSource = offline-add-to-project` | Active recipe only | `triggeredBy = AUTOMATION` when a recipe made the add; also `crm.candidate.associations` when departmentalization or project–job association is on |
| `candidates-microservice` (`master`) | `ProjectServices.create`, only for AI-sourcing add-to-project and create new lead | `crm-automation-commons` 6.1.0 | `cp_temporal_automation_trigger` (offline) | Active recipe only | `sourceInfo = MICROSERVICE_API` |

Payload (legacy):

```json
{
  "pt_dlc_topic": "cp_temporal_automation_online_trigger",
  "refNum": "<tenant>", "fieldId": "assignedToProject", "value": "",
  "transactionId": "<uuid>", "entity": "candidate", "onlineTrigger": true,
  "dataMap": { "userId": "<candidateId>", "projectId": "...", "parentId": "...",
               "triggeredBy": "<recruiterUserId | AUTOMATION>", "sourceInfo": "projects-workflows",
               "triggerTimestamp": "<date>" }
}
```

## 3. Target event for the Automation Engine

| Item | Today | Expected |
|---|---|---|
| Event key | `CANDIDATE_ADDED_TO_PROJECT` | Same, registered with the CEP platform |
| Topic / transport | `crm-core.crm-projects-workflows-api.crm-project-events`, direct Kafka (`KafkaProducerUtil.publish`), `request` wrapper | `cep.ingestion.domain-events` via LightSaber `/batch-data` |
| Envelope | spec 1.0; `dataClassification` empty; `publishedTimestamp` ISO string; `interfaceName`; no `delta`, no `partitionOn` | Unified domain event spec (1.0 or 2.0, to confirm) |
| Identifiers | PROJECT → `$.data.projectId`, CANDIDATE → `$.data.candidateId` | Same |
| Actor / origin | Always `WEB` + `recruiterUserId` | Distinguishes recruiter, automation, API, bulk |

## 4. Gaps

| # | Gap | Evidence | Owner team | Confidence |
|---|---|---|---|---|
| 1 | Not on the standard topic, not through LightSaber | `crm-projects-workflows-api/app/services/com/phenompeople/ProjectsService.java` `raiseCandidateAddedToProjectEvent` (`release`) | CRM Core | High |
| 2 | AI-sourcing and create-new-lead adds raise only the legacy trigger | `candidates-microservice/app/services/ProjectServices.java:186-214` (`master`) | CRM Core | High |
| 3 | No actor: an AE "add to project" step could re-trigger its own workflow | `ProjectsService.getTriggerBy` sets `AUTOMATION` for the legacy event only | CRM Core + AE | High |
| 4 | Envelope drift (see section 3) | `AppConstants.java` 470–517 (`release`) | CRM Core | High |
| 5 | Spec version unclear (1.0 here, 2.0 in PHEM-2498709) | Confluence + PHEM-2498709 | CEP platform | Medium |
| 6 | One synchronous send per candidate on bulk adds | `raiseCandidateAddedToProjectEvents` loop | CRM Core | Medium |

## 5. What the Automation Engine registers

- **Entity:** CANDIDATE (likely exists); PROJECT as a dynamic entity backed by the projects backend (`GET /projects`) if the trigger filters by project.
- **Event:** `topicName` `cep.ingestion.domain-events`, `eventCriteria` `metadata.eventKey eq CANDIDATE_ADDED_TO_PROJECT`, `tenantIdPath` `$.metadata.refnum`, `entityIdPath` `$.data.candidateId`, dependency `projectId → PROJECT`.
- **Trigger:** "Candidate added to project", filter on project (multi-select, equals), optional candidate / job filters, tenant scope.

## 6. Draft stories

### Story 1 – Core – BE – Publish CANDIDATE_ADDED_TO_PROJECT as a unified domain event for the Automation Engine

| Field | Proposed value |
|---|---|
| Product Experience : Product | Recruiter Experience (RX) → CRM - Core |
| Priority | P2 |
| Initiative Type | Feature Enhancement (confirm) |
| Fix Version | Backlog |
| UX Required | No |
| Parent Epic | TBD |

**User Story:**
As an Automation Engine workflow builder, I want an event every time a candidate is added to a project so that I can start a workflow from it, the same way CRM recipes use the "Added to Project" trigger today.

**Background / Context:**
The projects backend already publishes `CANDIDATE_ADDED_TO_PROJECT`, but on its own topic, outside LightSaber, without an actor and not on the AI-sourcing and create-new-lead paths. Model: PHEM-2643514 (Resource Management `EMPLOYEE_ADDED_TO_JOB`). This is part of Epic TBD.

**Acceptance Criteria:**

**Scenario 1: Recruiter adds candidates**
- Given a recruiter adds one or more candidates to a project from the UI, open API or bulk add
- When each candidate–project link is saved
- Then exactly one `CANDIDATE_ADDED_TO_PROJECT` event per candidate is sent through LightSaber `/batch-data` to `cep.ingestion.domain-events`

**Scenario 2: Every add path is covered**
- Given a candidate is added through AI-sourcing add-to-project or create new lead
- When the link is saved
- Then the same event is sent, with the same envelope

**Scenario 3: Automation-caused adds are marked**
- Given an automation adds the candidate
- When the event is sent
- Then `eventOrigin` (or an actor field agreed with AE) identifies the automation, so AE can prevent loops

**Scenario 4: Envelope follows the spec**
- Given any event is sent
- Then it has `dataClassification`, epoch `publishedTimestamp`, `eventOrigin.interfaceType`, `partitionOn` = refnum and `delta`, at the agreed `specVersion`

**Scenario 5: Failure never blocks the add**
- Given LightSaber is unavailable
- When a candidate is added
- Then the add succeeds and the failed send is logged with its `transactionId`

**Out of Scope:**
Registering the event in AE (Story 2); removing the legacy `assignedToProject` trigger (after migration).

**Technical Notes:**
- `crm-projects-workflows-api` (`release`): `ProjectsService.raiseCandidateAddedToProjectEvent`, `KafkaProducerUtil.publish`, `AppConstants` event constants.
- `candidates-microservice`: `ProjectServices.create` (AI sourcing, create new lead), or route these adds through the projects backend.
- Keep the legacy SDK call until all tenants are migrated.

**Open Questions:**

| Question | Owner | Status |
|---|---|---|
| Spec version 1.0 or 2.0? | CEP platform | Open |
| Route microservice adds through the projects backend or publish from both? | CRM Core | Open |

### Story 2 – AE – BE – Register "Candidate added to project" entity, event and trigger

| Field | Proposed value |
|---|---|
| Product Experience : Product | Automation Engine → Automation Engine - Core |
| Priority | P2 |
| Initiative Type | Feature Enhancement (confirm) |
| Fix Version | Backlog |
| UX Required | No |
| Parent Epic | TBD |

**User Story:**
As a workflow builder, I want a "Candidate added to project" trigger in the Automation Engine so that I can automate project pipelines without a CRM recipe.

**Background / Context:**
Depends on Story 1. This is part of Epic TBD.

**Acceptance Criteria:**

**Scenario 1: Event registered**
- Given Story 1 is in staging
- When AE registers the event under the CANDIDATE entity with `eventCriteria` `metadata.eventKey eq CANDIDATE_ADDED_TO_PROJECT`
- Then an add in staging is received and matched to the tenant and candidate

**Scenario 2: Project filter**
- Given the PROJECT entity is registered with a lookup of the tenant's projects
- When a builder configures the trigger
- Then they can select one or more projects, and only adds to those projects start the workflow

**Scenario 3: No loops**
- Given a workflow adds candidates to a project
- When its own add event arrives
- Then the workflow is not started again for that add

**Out of Scope:**
Producer changes (Story 1); migration of existing recipes (Story 3).

**Technical Notes:**
- Register via `/v1/automation-entities`, `/v1/automation-events`, `/v1/triggers` (`automation-service-2`).
- Confirm the AE runtime consumes `cep.ingestion.domain-events`.

**Open Questions:**

| Question | Owner | Status |
|---|---|---|
| Is a PROJECT entity registered already? | AE | Open |
| Platform-level loop prevention, or per trigger? | AE | Open |

### Story 3 – [Prefix TBD] – BE – Inventory and cut over "Added to Project" recipes to the Automation Engine

| Field | Proposed value |
|---|---|
| Product Experience : Product | Recruiter Experience (RX) → CRM - Automation |
| Priority | P2 |
| Initiative Type | Tech Debt (confirm) |
| Fix Version | Backlog |
| UX Required | No |
| Parent Epic | TBD |

**User Story:**
As a CRM Automations owner, I want every tenant using the "Added to Project" recipe trigger moved to an equivalent AE workflow so that we can retire the legacy trigger without customers losing automations.

**Background / Context:**
The legacy trigger fires only for tenants with an active recipe. This is part of Epic TBD.

**Acceptance Criteria:**

**Scenario 1: Inventory**
- Given the recipe store
- When the inventory runs
- Then we have the list of tenants and recipes using `assignedToProject`, with their filters

**Scenario 2: Filters carried over**
- Given the `TriggerConfig` entry for `assignedToProject`
- When it is compared with the AE trigger
- Then every legacy filter has an AE equivalent or a documented gap

**Scenario 3: No double firing**
- Given a tenant is cut over
- When a candidate is added to a project
- Then only the AE workflow runs, not the CRM recipe

**Out of Scope:**
Other CRM triggers.

**Technical Notes:**
- Legacy gate: `TriggerValidator.isActiveRecipeTrigger` (`crm-automation-commons`).

**Open Questions:**

| Question | Owner | Status |
|---|---|---|
| Jira prefix for CRM Automations stories | PM | Open |
| Standard cut-over mechanism per tenant | AE + CRM Automations | Open |

## 7. Open questions across teams

| # | Question | Owner team | Blocks |
|---|---|---|---|
| 1 | Does the AE runtime consume `cep.ingestion.domain-events`, a producer's own topic, or both via event routing? | AE | Story 1 topic choice |
| 2 | Spec version 1.0 or 2.0 for new events? | CEP platform | Story 1 |
| 3 | Is a PROJECT entity registered, with which lookup API? | AE | Story 2 filter |
| 4 | Number of tenants with active `assignedToProject` recipes; `TriggerConfig` export | CRM Automations | Story 3 size |
| 5 | Platform answer for loop prevention | AE | Stories 1 and 2 |

## 8. Effort (rough)

| Team | Work | Size |
|---|---|---|
| CRM Core | Topic and transport, envelope, actor, microservice paths, bulk check | S–M, ~4–7 dev days + QA |
| AE | Entity, event, trigger, staging check | S, ~2–4 days; +3–5 if PROJECT lookup APIs are new |
| CEP platform | Register `eventKey` | Ticket |
| CRM Automations | Inventory and cut-over | Unknown until the recipe count is known |

## 9. Sources

| Repo | Branch / commit | Date |
|---|---|---|
| `crm-projects-workflows-api` | `release` `5fce8e2` | 2026-11-03 |
| `candidates-microservice` | `master` | 2026-04-16 |
| `crm-automation-commons` | `release_6.1`, `release_7.1.1`, `release_7.1.5` | 2026-10-18 |
| `crm-automation-service`, `automation-search-service` | `release-patch` | 2026-10 |
| `automation-service-2` | `master` `52b1693d` | 2026-11-25 |
| `automation-ui-2` | `develop` `68b88273c` | 2026-10-09 |

Confluence / Jira: "CEP Domain Events KT" (CAN space), PHEM-2643514, PHEM-2498709.
