# Tokens

Use only these values. They already live as CSS variables in [css/shell.css](../css/shell.css). Do not invent hex codes.

## Color

| Token | Hex | Use |
| --- | --- | --- |
| `--n500` | `#353b46` | Titles, field labels |
| `--n400` | `#464f5e` | Control text, selected tab, chrome icons |
| `--n300` | `#637085` | Description, copy, hints, idle tab, divider |
| `--n200` | `#8c95a8` | Placeholder |
| `--n100` | `#aeb5c2` | Toggle off, layout idle border |
| `--n75` | `#d1d5dc` | Borders, canvas dots, divider rules |
| `--n50` | `#e8eaee` | Layout-preview fill, dropdown chips (not page background) |
| `--canvas` | `#f4f6fa` | Canvas fill |
| `--track` | `#f1f3f4` | Tab track |
| `--b40` | `#eae8fb` | DEFAULT icon, input hover/open ring, selected dropdown row |
| `--b200` | `#4d3ee0` | Node border, toggle on, checked checkbox, selected layout, accent |
| `--b300` | `#2927b2` | Selected dropdown row text |
| `--p400` / `--p50` | `#3c6d68` / `#d8f4f2` | TRIGGER icon |
| `--k300` / `--br50` | `#da5c30` / `#fbedd5` | CONDITION icon |
| `--danger` | `#d63a3a` | Required `*` |

## Type

Font: Poppins, fallbacks `-apple-system, "Segoe UI", sans-serif`. Remote stylesheet in the frame is the only allowed external asset.

| Role | Size / weight / line-height |
| --- | --- |
| Panel title | 16 / 600 / 24 |
| Panel description | 13 / 400 / 18 |
| Tab | 12 / 600 / 16 |
| Field label | 14 / 400 / 20 |
| Copy | 13 / 400 / 20 |
| Hint | 12 / 400 / 16 |
| Divider | 12 / 500, uppercase |
| Node group | 10 / 500 / 16, uppercase |
| Node title | 14 / 600 / 20 |
| Node summary | 10 / 400 / 16 |

## Space and radius

| Token | Value |
| --- | --- |
| Panel width | 502px |
| Canvas min width | 480px |
| Canvas padding | 48px vertical, 32px horizontal |
| Panel body padding | 24px |
| Title → description | 12px |
| Title block → tabs or fields | 28px |
| Field gap | 16px |
| Label → control | 8px |
| Control height | 48px |
| Control padding | 12px 16px |
| Control radius | 10px |
| Grouped card radius | 4px |
| Tab track radius | 10px |
| Tab item radius | 8px |
| Node radius | 10px |
| Toggle | 40×22, pill |
| Checkbox | 20×20, 4px radius |
| Dropdown menu | 8px below control, 10px radius |
| Dropdown option row | 48px, 24px side padding |
| Dropdown search | 40px, 8px radius |
| Chip | 32px, pill |
