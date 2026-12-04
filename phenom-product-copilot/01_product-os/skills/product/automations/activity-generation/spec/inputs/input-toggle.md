# Toggle

Text left, working switch right. Never stack the switch under the label.

```html
<label class="field toggle-row">
  <span class="toggle-row__text">
    <span class="field__label">Label</span>
    <span class="field__hint">Optional hint</span>
  </span>
  <input class="switch" type="checkbox" />
</label>
```

Add `checked` when default on. Add `disabled` when notes say the control cannot be used (mutex / dependent). Omit hint span if unused.
