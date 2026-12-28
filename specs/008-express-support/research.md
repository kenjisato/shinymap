# 008 Research

Prototype (outside the repo) of candidates C, D, D2, E, H and their apps:
<https://github.com/kenjisato/shinymap/issues/177#issuecomment-7485818433>.
Investigation of today's behavior:
<https://github.com/kenjisato/shinymap/issues/177#issuecomment-7471303317>.

## R1. How Express runs the app file

- Decision: rely on two facts, both read in shiny's source and observed.
  `create_express_app` runs the file once at startup under a stub session and
  tagifies the result (every session's page); `express_server` runs it again per
  session and discards the UI. `auto_output_ui()` is called only during the startup
  tagify (probe renderer: called in run 1 only).
- In every run, `DisplayFuncsTransformer` makes each render function, at top level or
  inside a `with` block, go to `sys.displayhook`; containers install their own hook in
  `__enter__` (py-shiny `memory-bank/expressMode.md`). So a `with` block sees the
  session's own renderer object in that session's run.
- Consequence: settings a block hands to its renderer are per session (no leak); a
  registry entry written by `auto_output_ui()` is written once, at startup.

## R2. `render_map` as a `Renderer`

- Decision: subclass `shiny.render.ui` and override `auto_output_ui` and `transform`
  (calling `super().transform(tag)` for HTML dependencies).
- Rationale: Shiny's documented pattern for custom outputs is a `Renderer` with
  `auto_output_ui()` (py-shiny docs, "custom component one-off"); `render.ui` is
  public and already does the tag → JSON step, so no private session API is used.
- Alternatives: `Renderer[...]` directly (would need `session._process_ui`, private).

## R3. The `with` form

- Decision: `OutputMapTags(TagList)` with its own `__enter__`/`__exit__` (about 20
  lines), not `RecallContextManager` (private).
- Rationale: Core keeps receiving a `TagList`; Express code writes the same call.
  Shiny keeps Express containers in `shiny.express.ui`, separate from Core; one name
  here is the maintainer's choice of "same shape as Core".
- No py-shiny or ecosystem precedent for an output that wraps its renderer;
  neighbours: `ui.hold()` (takes renderers, suppresses their output),
  `otel.suppress()` (changes renderers defined inside).
- Alternative: a `contextvars` value read when the renderer is created (as
  `otel.suppress` does). Rejected: the block still has to place the container and
  keep the renderer's own output off the page, which needs the displayhook anyway.

## R4. Shiny 1.4.0 lower bound and modules

- Prototype E on shiny 1.4.0 + htmltools 0.6.0: draws, click, SVG download, no leak
  between sessions. Same on 1.5.0.
- E inside `@express.module`, two instances (`a`, `b`) on 1.4.0 and 1.5.0: each draws
  its own color, clicks reach `a-result_click` / `b-result_click`, downloads match.
  IDs compared unnamespaced (`Renderer.output_id` has no module prefix; `output_map`
  resolves its own).
- CI: `uv run --with "shiny==1.4.0" ...` overlays shiny 1.4.0 on the locked env and
  keeps htmltools 0.6.0 (checked).

## R5. Shiny 1.9.0 + htmltools 0.7.0 (what `pip install shinymap` gets today)

PyPI's latest shiny is 1.9.0 and it requires `htmltools>=0.7.0`; the lock has shiny
1.5.0 + htmltools 0.6.0. So a new user runs a setup the lock does not test.

- Express mechanism unchanged in 1.9.0: `RecallContextManager`,
  `DisplayFuncsTransformer` and `_func_displayhook` are identical to 1.4.0;
  `run_express` only adds `PageHtmlDocument` handling; `Renderer.auto_output_ui`,
  `express.output_args` and `render.ui.transform` are unchanged
  (`Renderer.tagify()` now wraps in `TagList(...).tagify()` for htmltools 0.7).
- Prototype on 1.9.0 + 0.7.0, all as on 1.5.0: the `with` form, bare `@render_map`,
  `@express.module` with two instances, `StillLife(map=)` download, the Core app and
  the `ui.hold()` form draw and respond; two-session test: `with` form keeps each
  session's color, bare form keeps the startup run's color in every session (its
  only writer is `auto_output_ui()` at startup), `ui.hold()` form still leaks.
- Today's test suite with `uv run --with "shiny==1.9.0"` (lock untouched): 594
  passed, 2 skipped, 1 xfailed, 1 failed. The failure, `test_import_main_app`, is
  `ModuleNotFoundError: shiny_querynav` and fails the same way on the lock in an env
  synced without `--all-extras`; nothing fails because of shiny 1.9.0. New
  `ShinyDeprecationWarning`s on 1.9.0, which 0.4.x users see too:
  `render.download` → `render.download_button` / `render.download_link`
  (`examples/app_stilllife.py`, `kit/sketch/_tab_finish.py`) and
  `ui.output_text_verbatim()` (`examples/app_japan.py`, `kit/sketch/_tab_relabel.py`
  and others). `render.download_button` does not exist in shiny 1.4.0, so docs and
  examples cannot switch while 1.4.0 is supported.
- Old shiny with new htmltools: shiny 1.4.0 and 1.5.0 with htmltools 0.7.0 break
  every Express app at startup, a plain `ui.h3()` app included (`TypeError:
  Expected a fully tagified value ...`); Core apps work. shiny 1.4.0 and 1.5.0 allow
  `htmltools>=0.6.0`, so this is shiny's issue, not shinymap's; the lower-bound CI
  job must keep htmltools 0.6.0.
- Recommendation (lock is the maintainer's decision): move the lock to shiny 1.9.0 +
  htmltools 0.7.0, the setup users get; keep `shiny>=1.4.0` and test it in a
  lower-bound job with `--with "shiny==1.4.0" --with "htmltools==0.6.0"`. Without a
  lock change, add a latest-shiny job with `--with "shiny==1.9.0"` instead. The
  deprecations above go to a separate issue (they are not Express work).

## R6. Guard test for R1

- Decision: a unit test builds a fixture Express app with the public
  `shiny.express.wrap_express_app(path)` (startup run) and asserts the enclosed
  renderer received the block's settings; a negative fixture (no render function in
  the block) asserts the block's error. The per-session run is covered by the
  integration leak test (each session draws its own settings only if the hand-off
  happens in session runs).
