# Assembly rules

After the spec is complete:

1. Copy [html/frame.html](../html/frame.html).
2. Paste [css/shell.css](../css/shell.css) into the `<style>` tag **verbatim**. No extra rules. No activity-specific CSS. No inline `style` except the fieldset reset in checkbox/radio snippets.
3. Fill node from `20-node-preview.md`. Fill panel chrome, title, description.
4. If one tab: delete `.tabs` and keep a single `.fields` without `hidden`. If several: one button and one `.fields` per tab; first visible.
5. Per tab: sections in order (divider or collapsible → copy → fields). Use only snippets from modules you loaded.
6. Unique `id`s. The frame script has three blocks: tabs, dropdowns, outcome branches. Keep each block only if the page uses it (tab bar, a `.select`, a `data-outcomes-toggle`); delete the `<script>` only when none is used.
7. Run `99-validation-checklist.md`. Fail → fix from the kit. Do not patch with new CSS.
8. Save as `<activity-name-kebab>.html` in `02_personal-os/outputs/`, unless the user named another directory. Never write into `01_product-os/` or `.cursor/`.

Do not load unused input/composite files. Do not include unused widgets “for completeness.”
