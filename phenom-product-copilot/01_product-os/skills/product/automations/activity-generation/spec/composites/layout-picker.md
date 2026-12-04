# Layout picker

User Interface tab only, when spec has `layoutPicker` (notes mention layout / centered / split).

```html
<div class="layout-row">
  <label class="layout-card">
    <span class="layout-card__preview">
      <span class="line"></span><span class="line"></span><span class="line"></span>
    </span>
    <span><input type="radio" name="layout" value="centered" /> Centered</span>
  </label>
  <label class="layout-card">
    <span class="layout-card__preview split">
      <span class="media"></span>
      <span class="form"><span class="line"></span><span class="line"></span><span class="line"></span></span>
    </span>
    <span><input type="radio" name="layout" value="split" checked /> Split screen</span>
  </label>
</div>
```

Two equal 140px-high cards. Selected via `:has(input:checked)` / checked radio. Clickable. Do not add a third card unless the user explicitly named it **and** it can be built from this snippet (if not, ask).
