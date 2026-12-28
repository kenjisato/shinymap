# 008 Public API contract

## `output_map(id, outline=None, *, mode=None, aes=..., tooltips=None, view_box=None, layers=None, width="100%", height="320px", class_=None, style=None)`

Signature unchanged (also `Wash.output_map`).

- Returns a `TagList` (Core use unchanged).
- New: usable as `with output_map(...):` in Express. The block must contain exactly
  one `@render_map` (or `@<wash>.render_map`) whose function name / output ID equals
  `id`. Otherwise `TypeError` naming what the block takes. Places the container once;
  the enclosed renderer draws with this call's arguments.

## `render_map` / `Wash.render_map`

- Forms: `@render_map`, `@render_map()`, `@wc.render_map`, `@wc.render_map()`.
- Returns a Shiny `Renderer` (dev's `_MapRenderer` since #245), with `wash=` and
  `auto_output_ui()` added by 008.
- Value function returns `Map(...)`/a `MapBuilder` (drawn); anything else raises
  `TypeError` (#245).
- Where its settings come from: the `output_map` with its ID, read from the registry,
  which keeps each session's own (#71, #243); in Express that is the enclosing
  `with output_map(...)`, else, with no `output_map`, its own output:
  `output_map(<id>)` of its wash with `Display()`, sized by
  `@express.output_args(width=, height=, class_=, style=)`.

## `StillLife(builder, *, value=None, hovered=None, map_id=None, wash=None)`

Signature unchanged; `builder` may now also be a `@render_map` / `@<wash>.render_map`
function.

- Given one, StillLife calls its function (in the caller's reactive context; it runs
  again for every picture) and draws the returned `Map` with the settings
  `@render_map` reads for that output: `settings_for(<its resolved ID>) or {}`, the
  ID resolved in the module where the function was defined.
- `map_id=` or `wash=` with it → `ValueError`. An `async def` function → `TypeError`.
  A function returning anything but a `Map` (`None` included) → `TypeError`.
  `req()`'s silent exception passes through. `value=` / `hovered=` as with a `Map`.
