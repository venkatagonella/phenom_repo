# Checkbox group

```html
<fieldset class="field" style="border:0;padding:0;margin:0">
  <legend class="field__label">Label</legend>
  <div class="options">
    <label class="option"><input type="checkbox" class="check" name="GROUP_NAME" value="a" /> Option A</label>
    <label class="option"><input type="checkbox" class="check" name="GROUP_NAME" value="b" /> Option B</label>
  </div>
</fieldset>
```

Horizontal layout (`FieldLayout` HORIZONTAL): add `options--horizontal` on `.options`. Inline `style` on `fieldset` is allowed (reset only). No other inline styles.

Checkbox inputs always carry `.check`. More than 3 choices, or choices that are values of one field (statuses, sources, tags) → multi-select dropdown from [input-select.md](input-select.md), not a checkbox group.
