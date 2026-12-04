---
name: activity-generation
type: skill
description: "Activity Generation: turns meeting notes, a transcript or a field list into a standalone HTML preview of an Automation Engine workflow activity (dotted canvas with the activity node, 502px configuration panel). Uses the Automation Engine design system: tabs, design-system dropdowns (chips, search, select all), toggles, nested status-dependent fields and outcome branches. Not for implementing React in automation-ui."
requires: []
always: false
triggers: [activity generation, generate activity, build an activity, activity mock, activity prototype, automation engine activity, ae activity html, activity side panel, vibe code an activity]
metadata:
  owner: officiallybasti
  status: sandbox
  try: "/activity-generation Build the Dispose remaining candidates activity from these notes: <paste notes>"
  audience: "Automation Engine and CRM PMs"
---

# Activity generation

Produce **one self-contained `.html` file** that looks like the workflow editor: canvas + node on the left, configuration panel on the right.

Do not recall old skills (`activity-preview-html`, `activity-side-panel-html`) or invent CSS from memory.

## Before writing HTML

1. Read [spec/manifest.md](spec/manifest.md). Follow load order and precedence.
2. Read every **always-load** module listed there.
3. Run the interview in [spec/behavior/33-interview.md](spec/behavior/33-interview.md). **Ask** if a required slot is missing. Omit a slot only if the user **explicitly** waives it.
4. Build the normalized spec in [spec/behavior/31-state-model.md](spec/behavior/31-state-model.md). Apply [spec/behavior/32-tab-rules.md](spec/behavior/32-tab-rules.md).
5. Read **only** the `inputs/` and `composites/` files the spec actually uses.

Then assemble per [spec/assembly/90-assembly-rules.md](spec/assembly/90-assembly-rules.md). Copy CSS from [spec/css/shell.css](spec/css/shell.css) verbatim. Copy chrome from [spec/html/frame.html](spec/html/frame.html). Paste component snippets. Do not add CSS.

Pass [spec/assembly/99-validation-checklist.md](spec/assembly/99-validation-checklist.md) before delivering. If a check fails, fix from the kit only.

## Output

One offline HTML file (inline `shell.css`). Filename: `<activity-name-kebab>.html`.

- **Default save path:** `02_personal-os/outputs/` (see `policies/repo-structure.md`). Never write into `01_product-os/` or `.cursor/`.
- If the user specifies a directory, use that.
- Keep mocks out of `src/`.
- Chat: short **Assumptions** (waivers + nearest-type mappings) + path. Do not dump HTML in chat.
- Host with no filesystem (artifact panel): deliver the file there. Dump HTML in chat only if the host has no file channel.

## Out of scope

API endpoints, execution-flow graphs, branching logic (unless notes already define visible fields for them). Named outcome branches are labels only — see [spec/components/22-branch-outcomes.md](spec/components/22-branch-outcomes.md). Do not pixel-clone shipped first-party activities; compose from the whitelist.
