# Side panel shell

Chrome from [html/frame.html](../html/frame.html). Do not restyle.

Order: Help then Close (top right) → title → description → tabs (if more than one) → fields.

| Element | Rule |
| --- | --- |
| Width | 502px |
| Background | `#FFFFFF` |
| Left border | `1px solid #D1D5DC` |
| Body padding | 24px |
| Help / Close | 32×32 circular buttons, `1px solid #D1D5DC`, 8px gap. Real buttons. |
| Title | 16 / 600 / 24 / `#353B46` — spec `name` |
| Description | 13 / 400 / 18 / `#637085` — spec `description` |
| Title → description | 12px |
| Title block → tabs or first field | 28px |

## Tabs (`TabsNew`)

- Render `.tabs` only if `spec.tabs.length > 1`.
- Labels: Configuration, Advanced, User Interface. `data-tab` values: `CONFIGURATION`, `ADVANCED`, `USER_INTERFACE`.
- Segmented track. Never underline tabs, bottom borders, blue bars, or a coloured active indicator.
- Each tab is a button. Click shows its `.fields[data-panel]` and hides the others (`hidden`).
- Include a `.fields` panel for every tab in `spec.tabs`. First tab visible; others `hidden`.
- Keep the tab script from the frame. Do not write a second script.
