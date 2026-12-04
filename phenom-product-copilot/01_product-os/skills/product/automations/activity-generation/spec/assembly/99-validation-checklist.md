# Validation checklist

Must-pass before deliver:

1. Exactly one `.canvas` and one 502px `.panel`.
2. Canvas uses the required dotted background declaration.
3. Node has icon, uppercase group text (not a chip), title, and two-line-clamped summary.
4. Node `node--*` class matches `category` (icon palette only).
4b. Branches present iff `spec.branches` is set. One `.flow__label` per branch, no nested nodes, no colour coding.
5. All panels and controls use kit classes from `shell.css` only.
6. Tabs match `32-tab-rules.md`. Tab bar present iff more than one tab. Clicking tabs shows/hides panels if a bar exists.
7. Selects, inputs, toggles, radios, checkboxes, files, and collapsibles work offline. Every dropdown is a `.select` from `input-select.md`: chips + clear-all + select-all + search when multi, row highlight when selected, and the select script from `frame.html` is present.
8. Every control has a label/legend and unique `id`.
9. No activity-specific CSS. No unused whitelist widgets.
10. Every interview slot is filled or explicitly waived (Assumptions lists waivers and nearest-type mappings).
