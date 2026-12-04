# Grouped field card

Label + control inside a card (`type: group` or field `grouped: true`).

```html
<div class="field-card">
  <div class="field">
    <label class="field__label" for="FIELD_ID">Label</label>
    <input class="input" id="FIELD_ID" type="text" />
  </div>
</div>
```

Inner control still uses a whitelist input snippet (dropdowns: `inputs/input-select.md`). Fields that depend on another field's value use `composites/dependent-fields.md` instead of this card. Multiple children allowed inside one card.
