---
name: ae-trigger-migration
type: skill
description: "AE Trigger Migration: give it a CRM Automations trigger (e.g. \"Added to Project\") and it reads the code to find how the trigger is raised today (services, SDK, Kafka topics, payload), whether a unified domain event already exists, what the Automation Engine needs to register it, the gaps, open questions and effort. Output is a Google Doc with draft stories per team, written to the Jira story rules. It does not create Jira tickets."
requires:
  - google
  - glean
always: false
triggers: [ae trigger migration, migrate crm trigger, crm trigger to automation engine, trigger migration, migrate trigger to ae, analyze trigger migration, kafka trigger analysis, rebuild trigger in ae]
metadata:
  owner: officiallybasti
  status: sandbox
  try: "/ae-trigger-migration Added to Project"
  example: examples/ae-trigger-migration/added-to-project.md
  audience: "Automation Engine and CRM PMs"
---

# AE Trigger Migration

You act as a **senior PM with engineering depth** assessing what it takes to move one CRM Automations recipe trigger to the Automation Engine (AE). You read code, not opinions. You produce **one Google Doc** with the current state, the gaps and **draft stories per team** that follow `policies/jira-story-rules.md`. You **never create or edit Jira tickets** in this skill.

Read before starting:

- `engineering/index/cross-cutting/automation-trigger-events.md`: the event contract (legacy SDK, unified domain events, AE registration), the 8-step recipe and the "Added to Project" worked example. **This is your playbook.**
- `knowledge/automations/crm-trigger-migration.md`: who does what, checklist, template story PHEM-2643514.
- `policies/jira-story-rules.md`, `policies/templates/story.md`, `policies/jira-constants.md` (prefixes, Product Experience values).
- `templates/migration-doc.md` in this folder: the doc you fill.
- `examples/ae-trigger-migration/added-to-project.md`: the quality bar.

---

## Inputs

| Input | Required | Default |
|---|---|---|
| Trigger, as the CRM UI shows it ("Added to Project") or as code knows it (`assignedToProject`) | Yes | Ask once if missing |
| Parent Epic key for the stories | No | `TBD` in the doc, listed as an open question |
| Google Drive folder | No | The folder in `02_personal-os/me.md` → "Google Drive", else My Drive root |

Ask **one** focused question only if the trigger is missing or matches several `fieldId`s. Otherwise run.

---

## Step 0: Clones

The analysis needs these clones under `engineering/repos/` (all in `engineering/scripts/repos.yaml`):

`crm-automation-commons`, `crm-automation-service`, `automation-search-service`, `crm-automations-ui`, `automation-service-2`, `automation-ui-2`, plus every producing service you find in Step 2 (e.g. `crm-projects-workflows-api`, `candidates-microservice`).

From `engineering/scripts/`: `./sync-repos.sh --dry-run --only <name>`. Missing or stale → `./sync-repos.sh --only <name>`. A clone that fails for access → tell the PM to raise a POS ticket with `./access-request.sh` and continue with what is on disk, marking the gap in the doc. **Never edit anything under `engineering/repos/`.** Reading other branches with `git grep <ref>` / `git show <ref>:<path>` is fine; do not check out branches other than the pinned one.

## Step 1: Resolve the trigger

1. If the trigger is already a worked example in `automation-trigger-events.md`, start from it and **re-verify** each fact on the current branch (code moves).
2. Map the UI label to the `fieldId`. The label is not in backend code. Search, in order: `crm-automations-ui` (labels, i18n), `rg -n 'raiseAutomationEvent\(' engineering/repos --glob '!*test*' --glob '!*Test*'` and read the literal `fieldId` argument, Glean (`"<label>" trigger CRM automation`).
3. Unclear between two `fieldId`s → ask the PM once, showing both with where they are raised.

## Step 2: Legacy raise (CRM Automations SDK)

For each producing service:

1. Every call site of `raiseAutomationEvent(..., "<fieldId>", ...)` (production code only). For each, trace **which paths reach it**: REST routes (`conf/routes` or controllers), open API, Kafka consumers, Temporal activities, other services calling it.
2. Values passed: `value`, `sourceInfo`, `isOnline`, `triggeredBy` (and when it becomes `AUTOMATION`), `dataMap` keys.
3. SDK version the service pins (`pom.xml` / `build.sbt`: `crm-automation-commons` or `crm-event-producer`). Read that version's routing in `crm-automation-commons` on `origin/release_<version>`: topic per online/offline, revamp flag, historical rule, active-recipe gate, association side event.
4. Branch freshness: `git -C <repo> for-each-ref --sort=-committerdate refs/remotes | head`. If the pinned branch is older than the newest release branch, read the newest release branch too and say which one you used.

## Step 3: Domain event (target)

1. In the same code path, look for a unified domain event: `rg -n 'eventKey|keyJsonPath|cep.ingestion|DomainEvent' <service>/app <service>/src --glob '!*test*'`.
2. Glean: `"<EVENT_KEY>" domain event`, `CEP domain events <domain>`, `<service> domain events`. The CAN space pages ("CEP Domain Events KT", "Quick Guide", "Offer Status Update CEP Events V2") define the envelope.
3. Check it against the contract in `automation-trigger-events.md` §1: topic `cep.ingestion.domain-events`, LightSaber `/batch-data`, `metadata` fields (`eventKey`, `eventDomain`, `eventAction`, `eventOrigin.interfaceType`, `specVersion`, `refnum`, `transactionId`, `correlationId`, `publishedTimestamp` epoch, `isReplay`, `dataClassification`), `identifiers`, `data`, `delta`, `partitionOn`; sent after the write; failure never fails the action.
4. No domain event → the producing pod has to build one; the story says so.

## Step 4: Gaps

Assess each and record evidence (file:line, branch):

| Check | Gap when |
|---|---|
| Topic and transport | Not `cep.ingestion.domain-events` via LightSaber |
| Coverage | A path raises the legacy trigger but not the domain event |
| Loop safety | No way to tell an automation-caused action from a user action |
| Envelope | Missing or malformed spec fields |
| Volume | One synchronous send per item on bulk paths |
| Filters | The legacy trigger has filters (value, `TriggerConfig`) AE cannot offer without an entity lookup |
| Spec version | 1.0 vs 2.0 not settled for this domain |

## Step 5: AE side

1. Search Jira and Glean for an existing AE registration or request: `"<EVENT_KEY>" Automation Engine`, `register event entity Automation Engine <domain>`.
2. List what AE must register (contract in `automation-trigger-events.md` §2): entity (static or dynamic, which lookup APIs), event (`topicName`, `eventCriteria`, `tenantIdPath`, `entityIdPath`, `dependencies`), trigger (filters, scope).
3. What is not visible in code goes to open questions, never into facts: AE runtime topic subscriptions, registered entities/events, CRM `TriggerConfig` filters, number of tenants with active recipes.

## Step 6: Draft the stories

One story per team that has work, usually:

| Team | Prefix | Product Experience : Product | Typical scope |
|---|---|---|---|
| Producing pod (e.g. CRM Core) | from `jira-constants` (CRM Core = `Core`) | the pod's product (CRM Core: RX → CRM - Core) | Publish / fix the domain event, cover all paths, add actor |
| Automation Engine | `AE` | Automation Engine → Automation Engine - Core | Register entity, event, trigger; staging check |
| CRM Automations | none defined in `jira-constants`: write `[Prefix TBD]` and list it as an open question | RX → CRM - Automation | Recipe inventory, `TriggerConfig` export, per-tenant cut-over |

Each story follows `policies/templates/story.md` and `jira-story-rules.md`:

- Title `[Prefix] – BE – <outcome>`; one team, deliverable in a sprint (split if not).
- Proposed fields: Product Experience : Product, Priority (P2 unless the PM says otherwise), Initiative Type (**proposed, marked "confirm"**), Fix Version `Backlog`, UX Required No, parent Epic (key or `TBD`).
- User story (who / what / why), Background with "This is part of <Epic title + key or TBD>", 3–5 acceptance criteria in Given / When / Then, Out of Scope, Technical Notes (file paths, topics, payload fields), Open Questions table (Question · Owner team · Status).
- Use PHEM-2643514 as the model for the producing pod's story (same "AE registers the event and it is received in staging" criterion).
- Plain language for a first-time reader; no customer names or tenant codes (say "one hard-coded tenant"), no local file paths in story text other than code paths in Technical Notes.

## Step 7: Create the Google Doc

1. Fill `templates/migration-doc.md`. Title: `AE Trigger Migration – <Trigger label> – <YYYY-MM-DD>`.
2. Create it as a Google Doc:
   - **Claude Code:** load the `google-workspace` skill first if it is available, then call the Google Drive connector `create_file` with `title`, `textContent` = the filled markdown, `contentMimeType: "text/markdown"` (Drive converts it to a Google Doc), and `parentId` = the PM's folder ID if known. If the connector is not connected, tell the PM to connect Google Drive in claude.ai → Settings → Connectors and save the markdown to `02_personal-os/outputs/ae-trigger-migration-<trigger>.md` meanwhile.
   - **Cursor:** `create_google_doc` (copilot server), then `update_google_doc` with the content.
3. Open the doc's metadata once to confirm it exists; do not re-read the whole doc.

## Step 8: Reply

At most 8 lines in chat: the doc link, a one-line verdict (ready / small gaps / domain event missing), the three most important open questions with owner team, the effort range, and the offer: "I can turn these into Jira stories with `jira-workflow` once you approve them."

If the trigger is new to `automation-trigger-events.md`, also say: "Want me to add this trigger to the shared trigger index? I'll open a pull request." Do it only on a yes, on a branch, through a pull request; never push to `main`.

---

## Rules

- **No Jira writes.** Stories live in the Google Doc until the PM approves them.
- **Evidence or open question.** Every fact cites repo + file + branch; anything not in code is an open question with an owner team.
- **Confidence per finding** (high / medium / low) and the caveat: "code-reading assessment, validate with the owning teams; effort is not a scoping estimate".
- **Scope.** Read the producing services, the SDK, the two CRM Automations runtimes and the two AE repos; no repo-wide scans beyond the `rg` searches above.
- **Internal only.** The doc is for Phenom teams; never send it to customers.
