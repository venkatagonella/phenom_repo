# Migrating CRM Automations triggers to the Automation Engine

Last enriched: 2026-11-26 (code read of `crm-automation-commons`, `crm-projects-workflows-api` `release`, `candidates-microservice`, `crm-automation-service`, `automation-service-2` `master`, `automation-ui-2` `develop`; Confluence "CEP Domain Events KT"; PHEM-2643514). Not yet reviewed by the AE, CRM Core or CRM Automations teams. Code-level detail: [`engineering/index/cross-cutting/automation-trigger-events.md`](../../engineering/index/cross-cutting/automation-trigger-events.md).

**Run it for any trigger:** `/ae-trigger-migration <trigger>` (skill `skills/product/automations/ae-trigger-migration/`) repeats this analysis from code and writes a Google Doc with draft stories per team.

## The short version

* A CRM recipe trigger today is a **legacy SDK event**: services call the CRM Automations SDK (`crm-automation-commons`, the "CM SDK"), which sends `{refNum, fieldId, value, dataMap}` to a CRM-only Kafka topic, **and only when the tenant has a recipe on that trigger**.
* AE does not read those topics. AE triggers are built on **unified domain events** (spec 1.0: `metadata`, `identifiers`, `data`, `delta`) that pods publish through LightSaber `/batch-data` to `cep.ingestion.domain-events`.
* So migrating a trigger is: **(1) the owning pod publishes a domain event for the business action, (2) the AE team registers it in the Developer Portal as entity + event + trigger, (3) tenants are cut over recipe by recipe.** It is not a rebuild of the trigger logic.

## Who does what

| Team | Responsibility |
|---|---|
| Owning pod (e.g. CRM Core for projects) | Publish one domain event per business action, after the write succeeds, on every path that changes the data; never fail the action if the send fails; put it behind an environment flag |
| CEP platform | Register the new `eventKey` before anyone consumes it |
| AE team | Confirm `eventDomain`, register the entity (static or dynamic), the event (topic, criteria, tenant and entity paths, schema) and the trigger (filters) in the Developer Portal; verify in staging |
| CRM Automations | Provide the legacy `TriggerConfig` entry (filters) and the count of tenants with active recipes; support cut-over |

Template story: PHEM-2643514 (Resource Management publishes `EMPLOYEE_ADDED_TO_JOB` for AE) — same format, same AE dependency line, same "received in staging" acceptance criterion.

## Checklist per trigger

1. Which services raise the legacy trigger, and from which paths (UI, open API, bulk, automation action, other services)?
2. Does a domain event already exist for the same action? On which topic, in which envelope?
3. Does every legacy path also raise the domain event?
4. Can AE tell a user action from an automation action (loop prevention)? The legacy SDK sends `triggeredBy = AUTOMATION`.
5. Which filters does the legacy trigger offer (CRM `TriggerConfig`)? Which entity lookups does AE need for them?
6. How many tenants have active recipes on it, and how will both stacks be kept from firing during cut-over?

## Worked example — "Added to Project"

**Today**

* Every add path in the projects backend (`crm-projects-workflows-api`: UI, open API, bulk Kafka, automation action) ends in one method that raises **both** the legacy trigger `assignedToProject` and, since 2026-07, a domain event `CANDIDATE_ADDED_TO_PROJECT`.
* AI-sourcing add-to-project and create-new-lead run in `candidates-microservice` and raise **only** the legacy trigger.

**Gaps to close before AE can use `CANDIDATE_ADDED_TO_PROJECT`**

| # | Gap | Owner |
|---|---|---|
| 1 | Published straight to the pod's own topic (`crm-core.crm-projects-workflows-api.crm-project-events`), not to `cep.ingestion.domain-events` through LightSaber | CRM Core (or AE confirms it can register the own topic) |
| 2 | Missing on the AI-sourcing and create-new-lead paths | CRM Core |
| 3 | No actor: always `WEB` + recruiter; an AE "add to project" step could re-trigger its own workflow | CRM Core + AE |
| 4 | Envelope drift: empty `dataClassification`, text timestamp, `interfaceName` instead of `interfaceType`, no `delta` / `partitionOn` | CRM Core |
| 5 | Spec version unclear (1.0 in most pods, 2.0 in the application-domain test framework PHEM-2498709) | CEP platform |
| 6 | One synchronous send per candidate on bulk adds | CRM Core |

**Open questions**

*AE team*
1. Does the AE runtime consume `cep.ingestion.domain-events`, a producer's own topic, or both via event routing? Does a new topic need a deploy?
2. Are CANDIDATE and PROJECT entities registered? A project filter needs PROJECT as a dynamic entity backed by the projects API.
3. Trigger filter design: single or multi-select project; extra candidate / job filters?
4. Platform answer for loop prevention when a workflow step causes its own trigger.
5. Standard cut-over so a tenant never runs both the CRM recipe and the AE workflow.

*CRM Core*
1. Move `CANDIDATE_ADDED_TO_PROJECT` to `cep.ingestion.domain-events` via LightSaber `/batch-data`, at the agreed spec version.
2. Add it to the `candidates-microservice` paths, or route those adds through the projects backend.
3. Add actor (recruiter / automation / API) and request source.

*CRM Automations*
1. Number of tenants with active `assignedToProject` recipes.
2. Export of the `TriggerConfig` entry.

**Rough effort (code reading, validate with the teams)**

| Team | Work | Size |
|---|---|---|
| CRM Core | Topic and transport, envelope, actor, microservice paths, bulk check | S–M, ~4–7 dev days + QA |
| AE | Entity + event + trigger registration, staging check | S, ~2–4 days; +3–5 days if a PROJECT dynamic entity needs new lookup APIs |
| CEP platform | Register `eventKey` | Ticket |
| Migration | Map recipes to workflows, per-tenant cut-over | Unknown until the recipe count is known |

## Other CRM triggers seen in code (not yet assessed)

Legacy `fieldId`s raised through the SDK in cloned repos include `jobAssigned`, `removeFromProject`, `projectStage`, `profile` / `update`, `eventRegStatus`. Domain events already defined next to them in the projects backend: `PROJECT_CANDIDATE_STAGE_UPDATED`, `PROJECT_HIRING_TEAM_UPDATED`. Run the checklist above per trigger.
