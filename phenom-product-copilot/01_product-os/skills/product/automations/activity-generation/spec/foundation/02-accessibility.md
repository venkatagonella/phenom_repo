# Accessibility

- Every control has a visible `<label>` or `<legend>`. Unique `id` on every control. `for` matches `id`.
- Tabs, inputs, selects, checkboxes, radios, toggles, layout cards, Help, and Close are real buttons/inputs. Keyboard operable.
- Hidden tab panels use the `hidden` attribute (not `display:none` via extra CSS).
- Help and Close are `<button type="button">` with `aria-label`. No required navigation action.
- Required fields: red `*` in `.req` immediately after the label text.
- Disabled controls use the native `disabled` attribute (e.g. mutex toggle). Do not fake disable with a `<div>`.
- Do not simulate controls with non-semantic `<div>` click handlers.
- Tablist: `role="tablist"` on `.tabs`, `role="tab"` on each `.tabs__tab`, `aria-selected` tracks the active tab.
