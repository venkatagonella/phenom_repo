# Node preview

Informational only. Not draggable, selectable, or connected.

Matches workflow map nodes (`FeatureActivityNode` / `CandidateDetailsV2Node`): icon, uppercase **group** text, title, then summary. **No chip, pill, or category badge.**

`category` on the spec is `DEFAULT` | `TRIGGER` | `CONDITION`. It only sets icon palette (`node node--DEFAULT`). Do not render `DEFAULT` / `TRIGGER` / `CONDITION` as visible text unless that string is also the group name.

`groupName` is the caps label (e.g. `Data Capture` → DATA CAPTURE via CSS).

Paste:

```html
<article class="node node--DEFAULT">
  <div class="node__row">
    <div class="node__icon" aria-hidden="true">
      <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
        <rect x="1" y="1" width="6" height="6" rx="1.2" />
        <rect x="9" y="1" width="6" height="6" rx="1.2" />
        <rect x="1" y="9" width="6" height="6" rx="1.2" />
        <rect x="9" y="9" width="6" height="6" rx="1.2" />
      </svg>
    </div>
    <div class="node__heading">
      <p class="node__group">GROUP_NAME</p>
      <h2 class="node__title">ACTIVITY_NAME</h2>
    </div>
  </div>
  <p class="node__summary">MAP_SUMMARY</p>
</article>
```

- Width 264px. Never grow wider. Title and summary clamp at two lines.
- Summary uses spec `summary`, not the full panel description. Waived/empty after interview fallback: `Map description`.
- Replace the 4-square SVG only if the notes supply another icon as inline SVG using `currentColor`. Otherwise keep this fallback.
- Group text is plain uppercase type. Never a rounded pill/chip.
