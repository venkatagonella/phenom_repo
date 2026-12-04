# Select (dropdown)

Every dropdown uses the `.select` component: a 48px control, a floating menu, and the shared script in [html/frame.html](../html/frame.html). Never a native `<select>` (it can't show chips, search or checkboxes) and never an ad-hoc `div` + chevron.

## Look

- **Control:** white, `--n75` border, 10px radius. Hover and open: `--b200` border plus `--b40` ring. Chevron on the right turns up when open.
- **Placeholder:** `--n200`. Single value: plain text, truncated. Multi values: one grey `.chip` per value (`--n50` fill, pill, 13/500) with its own ×.
- **Clear all (×):** multi-select only, shown when at least one value is picked.
- **Menu:** white card, 10px radius, soft shadow, 8px below the control, same width.
- **Toolbar (multi):** select-all checkbox + search field (40px, 8px radius, magnifier), then a `--n75` rule.
- **Options:** 48px rows, 24px side padding, 14px text in `--n400`. Selected row: `--b40` fill and `--b300` text. Multi rows lead with a `.check` box (20px, 4px radius, `--b200` fill + white tick when checked).

## Multi-select

```html
<div class="field">
  <span class="field__label" id="FIELD_ID-label">Label<span class="req">*</span></span>
  <div class="select" data-select data-multiple data-placeholder="Select options">
    <div class="select__control" id="FIELD_ID" role="combobox" tabindex="0" aria-haspopup="listbox" aria-expanded="false" aria-labelledby="FIELD_ID-label">
      <div class="select__value"></div>
      <button type="button" class="select__clear" aria-label="Clear selection" hidden>
        <svg width="12" height="12" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M2 2l10 10M12 2L2 12" /></svg>
      </button>
      <span class="select__chevron" aria-hidden="true">
        <svg width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M1 1.5l5 5 5-5" /></svg>
      </span>
    </div>
    <div class="select__menu" hidden>
      <div class="select__toolbar">
        <input type="checkbox" class="check select__all" id="FIELD_ID-all" aria-label="Select all" />
        <label class="select__search">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="7" cy="7" r="5" /><path d="M11 11l3.5 3.5" /></svg>
          <input type="text" id="FIELD_ID-search" aria-label="Search options" />
        </label>
      </div>
      <div class="select__list" role="listbox" aria-multiselectable="true" aria-labelledby="FIELD_ID-label">
        <label class="select__option"><input type="checkbox" class="check" id="FIELD_ID-a" value="a" /> Option A</label>
        <label class="select__option"><input type="checkbox" class="check" id="FIELD_ID-b" value="b" /> Option B</label>
      </div>
    </div>
  </div>
</div>
```

## Single select

Same control without `data-multiple`, without `.select__clear`, and with radio rows (the radio is visually hidden; the row highlight shows the choice). Add a toolbar with only the search field when there are more than 7 options.

```html
<div class="field">
  <span class="field__label" id="FIELD_ID-label">Label<span class="req">*</span></span>
  <div class="select" data-select data-placeholder="Select option">
    <div class="select__control" id="FIELD_ID" role="combobox" tabindex="0" aria-haspopup="listbox" aria-expanded="false" aria-labelledby="FIELD_ID-label">
      <div class="select__value"></div>
      <span class="select__chevron" aria-hidden="true">
        <svg width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M1 1.5l5 5 5-5" /></svg>
      </span>
    </div>
    <div class="select__menu" hidden>
      <div class="select__list" role="listbox" aria-labelledby="FIELD_ID-label">
        <label class="select__option"><input type="radio" name="FIELD_ID" id="FIELD_ID-a" value="a" /> Option A</label>
        <label class="select__option"><input type="radio" name="FIELD_ID" id="FIELD_ID-b" value="b" /> Option B</label>
      </div>
    </div>
  </div>
</div>
```

## Include / Exclude filter

When a multi-select picks records to act on (statuses, sources, tags) and the notes allow "all except", put a `.segmented` toggle between the label and the control. Do not phrase the rule as two long radio sentences.

```html
<div class="segmented" role="radiogroup" aria-label="Include or exclude">
  <label class="segmented__option"><input type="radio" id="FIELD_ID-include" name="FIELD_ID-rule" value="include" checked /> Include</label>
  <label class="segmented__option"><input type="radio" id="FIELD_ID-exclude" name="FIELD_ID-rule" value="exclude" /> Exclude</label>
</div>
```

## Options

Pre-select by adding `checked` to the option input. If notes omit options, **ask**. Invent 2–4 only if the user says assume / just generate; list them in Assumptions.

A list of several choices the user can pick from is a multi-select dropdown, not a column of checkboxes. Use a checkbox group only for 2–3 independent on/off choices.
