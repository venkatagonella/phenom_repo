# Branch outcomes

Load only when the spec has `branches`. Renders the outcome paths leaving the activity node: a stem, a horizontal rail, and one labelled endpoint per branch.

Labels only. This is **not** an execution-flow graph — no downstream activities, no conditions on the rail, no arrowheads.

Wrap the node and the branches in `.flow`. The node keeps its own snippet from [20-node-preview.md](20-node-preview.md) unchanged.

```html
<div class="flow">
  <article class="node node--DEFAULT">
    <!-- node from 20-node-preview.md -->
  </article>
  <div class="flow__connector"></div>
  <div class="flow__branches">
    <div class="flow__branch"><span class="flow__label">BRANCH_ONE</span></div>
    <div class="flow__branch"><span class="flow__label">BRANCH_TWO</span></div>
  </div>
</div>
```

- Two branches is the default for an activity that can succeed or fail: `Completed` and `Failed`. Use the exact labels the notes give.
- Every `.flow__branch` is 160px. The rail spans first to last centre automatically, so three or more branches need no change.
- One `.flow__label` per branch. Plain text, no icon, no count, no colour coding. Failure is not red.
- Do not nest a second `.node` inside a branch. An endpoint is a label, not an activity.
- No branches on the spec → omit `.flow` entirely and place the bare `<article class="node">` in the canvas.

## Outcome toggle (Advanced)

When the user can choose between one outgoing path and separate outcome paths, add a `boolean` on the **Advanced** tab and render both canvas states. The script in `frame.html` shows one or the other.

```html
<label class="field toggle-row" for="separate-outcomes">
  <span class="toggle-row__text">
    <span class="field__label">Separate outcomes</span>
    <span class="field__hint">Adds a Completed and a Failed branch so each can lead to its own next activity. Off: one branch for all candidates.</span>
  </span>
  <input class="switch" type="checkbox" id="separate-outcomes" data-outcomes-toggle />
</label>
```

Canvas: keep one `.flow`, give the single path and the split paths their own `.flow__branches` with `data-outcome`.

```html
<div class="flow__branches" data-outcome="single">
  <div class="flow__branch"><span class="flow__label">Next</span></div>
</div>
<div class="flow__branches" data-outcome="split">
  <div class="flow__branch"><span class="flow__label">Completed</span></div>
  <div class="flow__branch"><span class="flow__label">Failed</span></div>
</div>
```

`.flow__branches[hidden]` is handled in `shell.css`. Toggle off by default unless the notes say otherwise.
