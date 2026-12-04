# Dependent fields

Fields that only exist because of the value picked in a parent field (for example a hiring status that needs a disposition reason and customer-specific required fields). Nest them under the parent: a connector rail on the left and a tinted card. Everything stacks vertically, one field per row.

Put the `.dependent` block **inside** the parent's `.field`, after its hint.

```html
<div class="field">
  <span class="field__label" id="PARENT_ID-label">Parent label<span class="req">*</span></span>
  <!-- single select from inputs/input-select.md -->
  <p class="field__hint">Only values configured as valid transitions are shown.</p>
  <div class="dependent">
    <div class="dependent__card">
      <!-- first dependent field, e.g. a single select with its own .field__hint -->
      <p class="dependent__heading">Additional required fields</p>
      <!-- further fields, one per row -->
      <p class="field__hint">These fields are provided by the selected value and can differ by customer.</p>
    </div>
  </div>
</div>
```

- Use `.dependent__heading` only to introduce a second group inside the card. No heading for a single field.
- Children use the normal input snippets (`input-select.md`, `input-date.md`, …). No side-by-side columns.
- Do not nest a `.dependent` inside another `.dependent`.
