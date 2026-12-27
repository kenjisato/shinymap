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

## `StillLife(builder, *, value=None, hovered=None, map_id=None, wash=None, map=None)`

- New `map=`: what `output_map(...)` returned (`with output_map(...) as out:` in
  Express, `out = output_map(...)` in Core). The picture uses that call's settings,
  not the registry; anything else raises `TypeError`. Exclusive with `map_id=` and
  `wash=` (`ValueError`), and with a `Wash.build()` builder, as `map_id=` is today.
