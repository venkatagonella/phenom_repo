# Canvas

Matches the Developer Portal preview surface.

Required declaration (already in `shell.css` as `.canvas`):

```css
background-color: #F4F6FA;
background-image: radial-gradient(circle, #D1D5DC 1px, transparent 1px);
background-size: 14px 14px;
```

- Dotted background is mandatory. No grid, solid gray canvas, image, or decorative shapes.
- Center the node in the canvas when space allows (flex align/justify center).
- Padding: 48px vertical, 32px horizontal.
- Do not add minimaps, zoom controls, or extra workflow nodes.
- Branches: only when the notes name outcome paths. Render with [components/22-branch-outcomes.md](../components/22-branch-outcomes.md) — never hand-drawn connectors.
