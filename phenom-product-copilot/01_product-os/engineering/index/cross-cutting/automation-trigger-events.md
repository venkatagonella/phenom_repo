---
name: automation-trigger-events
type: index
description: "Cross-cutting index — how product services raise automation trigger events (legacy CRM Automations SDK vs unified domain events), how the Automation Engine registers them, and a repeatable recipe for migrating a CRM trigger to AE."
last_reviewed: 2026-11-26
---

# Automation Trigger Events — Cross-Cutting Baseline

Trigger events are produced by every pod and consumed by two automation stacks, so they do not route through `taxonomy.md`. Start here for any question shaped like:

- "Which Kafka topic and payload does CRM trigger X raise?"
- "How do we rebuild CRM trigger X in the Automation Engine (AE)?"
- "What does a pod have to publish so AE can use it as a trigger?"
- "Is event X already published in the unified domain event format?"

Product view of the same topic (migration approach, open questions, effort): [`knowledge/automations/crm-trigger-migration.md`](../../../knowledge/automations/crm-trigger-migration.md).

## Branches read

| Repo | Branch / commit | Date |
|---|---|---|
| `crm-automation-commons` | `release_6.1`, `release_7.1.1`, `release_7.1.5` | 2026-10-18 |
| `crm-automation-service` | `origin/release-patch` | 2026-10-06 |
| `automation-search-service` | `origin/release-patch` | 2026-10-04 |
| `crm-projects-workflows-api` | `release` `5fce8e2` | 2026-11-03 |
| `candidates-microservice` | `master` | 2026-04-16 |
| `automation-service-2` | `master` `52b1693d` | 2026-11-25 |
| `automation-ui-2` | `origin/develop` `68b88273c` | 2026-10-09 |

---

## 1. Two ways a trigger event is raised today

| | Legacy: CRM Automations SDK ("CM SDK") | Target: unified domain event (CEP) |
|---|---|---|
| Library / pattern | `crm-automation-commons` → `CRMAutomationUtils.raiseAutomationEvent(metaData, refNum, fieldId, value, sourceInfo, isOnline, triggeredBy)` | Each service builds the envelope (HRM: `DomainEventService` in `hrm-spring-commons`; CRM: per service) |
| Transport | LightSaber HTTP → Kafka, target topic in `pt_dlc_topic` | LightSaber `/batch-data` → Kafka |
| Topic | `cp_temporal_automation_trigger` (offline) / `cp_temporal_automation_online_trigger` (online, plus one hard-coded tenant). 6.x without flag `engineering_automationRevamp`: `cp_automation_trigger` / `cp_automation_online_trigger`. Events > 5 days old: `cp_automation_historical_trigger` | `cep.ingestion.domain-events` |
| Identity of the trigger | `fieldId` (+ optional `value`), e.g. `assignedToProject`, `jobAssigned`, `profile`/`update` | `metadata.eventKey`, e.g. `CANDIDATE_ADDED_TO_PROJECT` |
| Sent when | **Only if the tenant has an active recipe on `fieldId[|value]`** (`TriggerValidator.isActiveRecipeTrigger`, cached per parent refNum) | Always, after the business write succeeds |
| Consumer | CRM Automations runtime (`crm-automation-service`, `automation-search-service`) | CEP platform; AE when the event is registered in the Developer Portal |
| Trigger catalogue | Mongo `TriggerConfig` collection (data, not code) | AE `AutomationEventDefinition` + `AutomationTrigger` (data, registered via the Portal) |

### Legacy SDK payload (`TriggerEvent`, `automation-search-service`)

```json
{
  "pt_dlc_topic": "cp_temporal_automation_online_trigger",
  "transactionId": "<uuid>",
  "refNum": "<tenant>",
  "entity": "candidate",
  "fieldId": "assignedToProject",
  "value": "",
  "onlineTrigger": true,
  "dataMap": {
    "userId": "<candidateId>", "projectId": "...", "parentId": "...",
    "triggeredBy": "<recruiterUserId | AUTOMATION>",
    "sourceInfo": "projects-workflows",
    "triggerTimestamp": "<date>"
  }
}
```

Code: 6.x `src/main/java/com/phenompeople/crm/kafka/CRMAutomationUtils.java`, `kafka/services/CRMAutomationService.java`, `kafka/utils/TriggerValidator.java`; 7.x `crm-event-producer/.../EventProducer.java`, `services/EventProducerService.java`. Consumers pin different SDK versions (3.0 → 7.1.x): read `origin/release_<version>` that matches the consumer's `pom.xml` / `build.sbt`.

**Association side event:** for `jobAssigned`, `assignedToProject`, `removeFromProject`, `eventRegStatus|Registered` the SDK also sends to `crm.candidate.associations` (or the departmentalization topic from config), gated by `feature_departmentalization*` / `feature_consentBasedAccessControl` / `projects_enableJobAssociation*`. It is skipped when `sourceInfo = MICROSERVICE`.

### Unified domain event envelope (spec 1.0)

```json
{
  "pt_dlc_topic": "cep.ingestion.domain-events",
  "partitionOn": "<refnum>",
  "metadata": {
    "eventKey": "...", "eventDomain": "...", "eventAction": "...",
    "eventOrigin": { "product": "CRM", "capability": "...", "interfaceType": "WEB|API|..." },
    "specVersion": "1.0", "refnum": "...", "transactionId": "...", "correlationId": "...",
    "publishedTimestamp": 0, "isReplay": false, "dataClassification": "PII|PUBLIC"
  },
  "identifiers": [ { "entityName": "CANDIDATE", "keyJsonPath": "$.data.candidateId" } ],
  "data": { },
  "delta": { "before": {}, "after": {}, "changedFields": [] }
}
```

References (Confluence, CAN space): "CEP Domain Events KT", "CEP Domain Events — Quick Guide", "Offer Status Update CEP Events V2" (JSON schema). New `eventKey` values must be registered with the CEP platform team before downstream use. Open: the application-domain test framework (PHEM-2498709) states `specVersion` 2.0 — confirm which version new events use.

---

## 2. How AE registers an event and a trigger

AE configures; it does not execute. Runtime is `automation-engine-core` (not cloned), so which topics the runtime actually subscribes to is not visible in code.

| Object | API (`automation-service-2`) | Model | Portal UI (`automation-ui-2`) | Permission |
|---|---|---|---|---|
| Entity | `/v1/automation-entities` | `AutomationEntity`: `STATIC` (fixed schema) or `DYNAMIC` (`entityDataApiInfo`, `schemaInfo`, `fieldInfo` = endpoints AE calls to hydrate / list fields) | `src/pages/developer/EntityEventManagement.tsx`, `EntityDetails/` | — |
| Event | `/v1/automation-events` (+ `/payloads` for the sample payload) | `AutomationEventDefinition`: `name`, `handle`, `topicName`, `kafka` (DEFAULT / BATCH), `eventCriteria` (rule tree, e.g. `metadata.eventKey eq X`), `primaryEntity`, `dependencies` [`fieldIdentifier` → `entity`], `hasMultipleEntityItems`, `tenantIdPath`, `entityIdPath`, `eventContainsEntity`, `entityPath`, `projections` (PASS_THROUGH / INCLUDE / EXCLUDE / MIXED) | `EntityDetails/Events.tsx`, `EventCriteriaSchema.ts`, `ProjectionPolicySchema.ts` | `EVENT:all` |
| Trigger | `/v1/triggers` (+ `/entity-events`) | `AutomationTrigger`: `entity`, `event`, `filters` (SINGLE / MULTI, EQUALS), `additionalFilters` on shared entities, `scope` GLOBAL / TENANT, `automationTypeId`, `tags` | `src/pages/developer/TriggerLibrary/` | `TRIGGER:all` |
| Event routing | `/v1/event-routing-configs` | `EventRoutingConfig`: source `topic`, `eventCriteria`, type DEFINITIVE / INFERRED, output WORKFLOW_SIGNAL / GENERIC_REROUTE (`targetTopic`, `identifierPath`, `dataTransformation`) | — | — |
| Event enrichment | `/v1/event-enrichments` | tenant defaults merged into events | — | — |

Expected split of work, as written in the newest example (PHEM-2643514, Resource Management `EMPLOYEE_ADDED_TO_JOB`):

1. **Producing pod**: emits one unified domain event per business action through LightSaber `/batch-data` to `cep.ingestion.domain-events`, only after the write succeeds; a failed send is logged and never fails the action; behind an environment flag.
2. **AE team**: confirms `eventDomain`, registers the event and its static schema under the entity, verifies it is received in staging, then builds the trigger.

---

## 3. Recipe: migrate a CRM trigger to AE

1. **Find the legacy raise.** `rg 'raiseAutomationEvent\(.*"<fieldId>"' repos/ --glob '!*test*'`. List every producing service and the paths that reach it (UI, open API, bulk Kafka, Temporal action, other services).
2. **Read the SDK version** the producer pins and note topic, gating, `triggeredBy`, `sourceInfo`.
3. **Look for an existing domain event** in the same code path (`eventKey`, `identifiers`, `keyJsonPath`, `cep.ingestion`). Check topic, transport and envelope against section 1.
4. **Diff coverage.** Every path that raises the legacy trigger must raise the domain event, or AE misses those cases.
5. **Check loop safety.** The legacy SDK carries `triggeredBy = AUTOMATION`; the domain event needs an equivalent (`eventOrigin.interfaceType` or an actor field) so an AE workflow does not re-trigger itself.
6. **Get the legacy filters** from the `TriggerConfig` entry (data, ask CRM Automations) so the AE trigger offers the same filters.
7. **Register in AE**: entity (dynamic if the trigger filter needs a lookup list), event, trigger (section 2).
8. **Plan cut-over**: per tenant, disable the CRM recipe when the AE workflow goes live; both stacks would otherwise fire.

---

## 4. Worked example — "Added to Project" (`assignedToProject`)

**Producers**

| Service | Path | Legacy SDK event | Domain event |
|---|---|---|---|
| `crm-projects-workflows-api` | `ProjectsService.assignCandidatesToProject` — reached from `POST /assignCandidatesToProject`, `POST /projects/candidates/:projectId`, `POST /i/automation/assignCandidatesToProject`, open API, `AddToProjectBatchKafkaProcessor`, Temporal `AssignCandidatesToProjectActionActivityImpl` | Yes (`raiseEventForAssignCandidateToProject`, SDK `crm-event-producer` 7.1.1, `sourceInfo=projects-workflows`, online unless `requestSource=offline-add-to-project`, `triggeredBy=AUTOMATION` when a recipe adds) | Yes (`raiseCandidateAddedToProjectEvent`, since 2026-07) |
| `candidates-microservice` | `ProjectServices.create` — only for `PUP_AISourcing_AddToProject` and create-new-lead | Yes (SDK 6.1.0, `sourceInfo=MICROSERVICE_API`, offline) | **No** |

**Domain event as published today** (`crm-projects-workflows-api`, `ProjectsService.java` ~line 2046)

- Topic `crm-core.crm-projects-workflows-api.crm-project-events`, sent **directly** with `KafkaProducerUtil.publish` (batch-kafka cluster, key = event name), not through LightSaber.
- Wrapper `{pt_dlc_topic, timestamp, event, request: {metadata, identifiers, data}, ls_batch:false, ls_timestamp}`.
- `metadata`: `eventKey=CANDIDATE_ADDED_TO_PROJECT`, `eventDomain=PROJECT`, `eventAction=UPDATE`, `specVersion=1.0`, `refNum`, `transactionId`=`correlationId`, `publishedTimestamp` (ISO string), `publishedTimeInEpoch`, `isReplay=false`, `dataClassification=""`, `eventOrigin {product: CRM, capability: PROJECT, interfaceName: WEB}`, `recruiterUserId`.
- `identifiers`: PROJECT → `$.data.projectId`, CANDIDATE → `$.data.candidateId`. `data`: `projectId`, `candidateId`.
- Same service also defines `PROJECT_CANDIDATE_STAGE_UPDATED` and `PROJECT_HIRING_TEAM_UPDATED`.

**Gaps against the AE / CEP contract**

1. Own topic and direct Kafka instead of `cep.ingestion.domain-events` via LightSaber `/batch-data`; `request` wrapper not stripped.
2. Not raised on the `candidates-microservice` paths (AI sourcing, create new lead).
3. No actor: origin is always `WEB`, recruiter only; the legacy `triggeredBy=AUTOMATION` is lost (loop risk).
4. Envelope drift: empty `dataClassification`, ISO `publishedTimestamp`, `interfaceName` instead of `interfaceType`, no `delta`, no `partitionOn`.
5. One synchronous publish per candidate in a loop — check bulk volume.

**AE registration this needs**: CANDIDATE entity, PROJECT entity (dynamic, backed by the projects API, e.g. `GET /projects`, if the trigger filters by project), event with `eventCriteria` `metadata.eventKey eq CANDIDATE_ADDED_TO_PROJECT`, `tenantIdPath` `$.metadata.refnum`, `entityIdPath` `$.data.candidateId`, dependency `projectId → PROJECT`; trigger with a project filter.

---

## Not visible in code (do not invent)

1. Which topics the AE runtime (`automation-engine-core`) subscribes to, and whether a new topic needs a deploy.
2. Registered AE entities, events and triggers (Mongo, via the Portal).
3. CRM `TriggerConfig` entries and the number of tenants with active recipes per trigger.
4. Whether LightSaber strips the `request` wrapper on `/batch-data`.
