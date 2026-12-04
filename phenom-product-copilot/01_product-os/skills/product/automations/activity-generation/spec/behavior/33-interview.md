# Interview

Work like Developer Portal activity chat: gate on slots. Do **not** assume. Omit a slot only if the user **explicitly** says skip / don’t need / just generate / assume the rest.

Never ask about width, dots, tab chrome, fonts, or colors.

## Required slots

Ask if missing:

1. **Identity** — activity name. Do not invent a product name.
2. **Description** — panel subtitle.
3. **Map summary** — node text. If user waives → `Map description`.
4. **Fields** — at least one field, section, or explicit “chrome only / no fields”.
5. **Candidate-facing?** — does the other end see or fill something? Drives User Interface (see `32-tab-rules.md`).
6. **Advanced?** — extra expert/capability settings? Drives Advanced.
7. **Category** — DEFAULT / TRIGGER / CONDITION for **icon color only**. If user waives → DEFAULT. Do not show this as a chip.
8. **Group name** — uppercase label on the node (e.g. Data Capture). If user waives → `Activities`.

## Optional slot

**Branches** — outcome paths leaving the node. Never ask for these; render them only when the notes name them. Notes that say "two default branches" without labels → `Completed` and `Failed`, recorded in Assumptions.

Dropdown options missing → ask. Invent 2–4 only after assume/just generate. A field that picks several values of one kind is `dropdown` with `multiple: true`; add `includeExclude: true` when the notes allow "all except".

## Batching

One question batch per turn when several slots are empty. Stop asking once every slot is filled or waived.

## “Just generate”

Fill remaining slots with documented fallbacks and list every fallback in Assumptions. Still do not invent widgets outside the whitelist.

## Gate to HTML

Not “every module exists.” Gate is: **every required slot is filled or explicitly waived.** Then assemble.
