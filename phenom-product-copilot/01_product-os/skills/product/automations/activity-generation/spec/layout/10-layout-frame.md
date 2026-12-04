# Layout frame

Two-column app frame filling the viewport. Siblings: `.canvas` then `.panel`. Copy from [html/frame.html](../html/frame.html).

| Region | Rule |
| --- | --- |
| Canvas | All remaining width; never below 480px |
| Panel | Exactly 502px including padding and border; fixed to the right |

- Horizontal flex (`.app`). Do not stack the node above the panel on narrow viewports. If viewport < 1024px, allow horizontal page scroll (`min-width` on `.app`).
- Panel is a flush white column with `1px solid #D1D5DC` left border. Not a floating card. No outer shadow. No 12px outer radius on the page.
- Canvas scrolls if content overflows. Panel `height: 100vh; overflow-y: auto`.
- Do not use page background `#e8eaee` or a centered 502px card on gray. That is the retired side-panel demo.
