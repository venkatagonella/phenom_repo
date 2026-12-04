# Manifest

Read this file first after `SKILL.md`. Then read listed modules in order. Do not load unused `inputs/` or `composites/` files.

## Precedence (high → low)

1. This manifest
2. [css/shell.css](css/shell.css) and [html/frame.html](html/frame.html)
3. Numbered modules in this pack
4. The normalized activity spec
5. Assumptions recorded with the output

Conflict → higher wins. Never add CSS, colors, radii, fonts, or widgets that are not in this pack.

## Always-load (every run)

1. [foundation/01-tokens.md](foundation/01-tokens.md)
2. [foundation/02-accessibility.md](foundation/02-accessibility.md)
3. [layout/10-layout-frame.md](layout/10-layout-frame.md)
4. [layout/11-canvas.md](layout/11-canvas.md)
5. [components/20-node-preview.md](components/20-node-preview.md)
6. [components/21-side-panel-shell.md](components/21-side-panel-shell.md)
7. [behavior/30-interactions.md](behavior/30-interactions.md)
8. [behavior/31-state-model.md](behavior/31-state-model.md)
9. [behavior/32-tab-rules.md](behavior/32-tab-rules.md)
10. [behavior/33-interview.md](behavior/33-interview.md)
11. [assembly/90-assembly-rules.md](assembly/90-assembly-rules.md)
12. [assembly/91-prohibited-variations.md](assembly/91-prohibited-variations.md)
13. [assembly/99-validation-checklist.md](assembly/99-validation-checklist.md)
14. [css/shell.css](css/shell.css)
15. [html/frame.html](html/frame.html)

## On-demand (spec field `type` → file)

Load a file only if the spec uses that type.

| Spec `type` | Module |
| --- | --- |
| `text` | [inputs/input-text.md](inputs/input-text.md) |
| `textarea` | [inputs/input-textarea.md](inputs/input-textarea.md) |
| `number` | [inputs/input-number.md](inputs/input-number.md) |
| `date` | [inputs/input-date.md](inputs/input-date.md) |
| `dropdown` (single or `multiple`) | [inputs/input-select.md](inputs/input-select.md) |
| `checkbox` | [inputs/input-checkbox.md](inputs/input-checkbox.md) |
| `radio` | [inputs/input-radio.md](inputs/input-radio.md) |
| `boolean` | [inputs/input-toggle.md](inputs/input-toggle.md) |
| `media` | [inputs/input-file.md](inputs/input-file.md) |
| `divider` | [composites/section-divider.md](composites/section-divider.md) |
| `copy` | [composites/instructional-copy.md](composites/instructional-copy.md) |
| `group` | [composites/grouped-field-card.md](composites/grouped-field-card.md) |
| field with `dependsOn` | [composites/dependent-fields.md](composites/dependent-fields.md) |
| collapsible section | [composites/collapsible-section.md](composites/collapsible-section.md) |
| `layoutPicker` on spec | [composites/layout-picker.md](composites/layout-picker.md) |
| `branches` on spec | [components/22-branch-outcomes.md](components/22-branch-outcomes.md) |

Unknown type → nearest row + ask if ambiguous. Do not invent a module.

## Aliases into whitelist

`string`, `input`, `template` → `text`  
`select`, `multiselect`, `multi-select` → `dropdown` (`multiselect` sets `multiple: true`)  
`toggle`, `switch`, `flag` → `boolean`  
`file`, `upload` → `media`  
`section`, `separator` → `divider`  
paragraph / helper that is not a field hint → `copy`
