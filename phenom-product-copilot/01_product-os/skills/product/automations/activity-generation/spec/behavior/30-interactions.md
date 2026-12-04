# Interactions

Must work offline. No network except the optional Poppins font.

- Tab click: set `aria-selected` on the clicked `.tabs__tab`; set `hidden` on every `.fields` whose `data-panel` is not the target. Use the script in `frame.html` only.
- Inputs accept values. Checkboxes, radios, and `.switch` change state.
- Dropdowns (`[data-select]`) use the select script in `frame.html` only: click or Enter opens, Escape or an outside click closes, a single-select closes after a pick, a multi-select stays open and renders chips, × removes a chip, clear-all empties it, select-all ticks every visible option, search filters the rows.
- Collapsible sections use `<details>` — no extra JS.
- Layout cards select via radio `:checked`.
- Help and Close do not need to navigate. They must still be buttons.
- Do not add hover menus, drag-and-drop, or toasts unless a whitelist snippet already includes them (none do).
