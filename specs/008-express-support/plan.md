# 008 Shiny Express support: Implementation Plan

**Goal:** In Express, `with output_map(...)` encloses its `@render_map`, as decided in
[spec.md](spec.md) (candidate E); `render_map` becomes a Shiny `Renderer` that also
draws alone; `StillLife(<render_map function>)`. Core apps unchanged.

**Architecture:** Two small Python pieces on top of today's code, no JS change.

- `render_map`'s renderer (`_MapRenderer`, a `shiny.render.renderer.Renderer` since
  #245 on dev) takes the wash (`__init__(self, _fn=None, *, wash)`) and gains
  `auto_output_ui(**kwargs)`, which returns `wash.output_map(self.output_id,
  **kwargs)`. `transform()` is dev's: it reads the settings with `settings_for()`
  from the registry, which keeps each session's own since #71 (#243).
  (Before the sync with dev on 2026-12-27, T001 had its own `RenderMap(render.ui)`
  and the block handed its settings to the renderer; the scoped registry made that
  hand-off unnecessary.)
- `_output_map` returns `OutputMapTags`, a `TagList` subclass with `__enter__` /
  `__exit__`. It keeps this call's settings (the dict `_output_map` already builds and
  records in the registry). `__enter__` installs a `sys.displayhook` that
  collects what the block displays; `__exit__` restores the hook, checks the block
  held exactly one `@render_map` with the block's ID, and displays the container
  (`TagList(*self)`) to the previous hook. This is the mechanism of Express's own
  containers (py-shiny `RecallContextManager`, private, so not imported).

**Research:** [research.md](research.md) (prototype results on shiny 1.4.0, 1.5.0 and
1.9.0, modules, htmltools 0.7.0, today's suite on 1.9.0). **Contract:** [contracts/api.md](contracts/api.md).
**Validation:** [quickstart.md](quickstart.md). No `data-model.md`: no new data.

Paths: `src/` = `packages/shinymap/python/src/shinymap/`, `tests/` =
`packages/shinymap/python/tests/`, `examples/` = `packages/shinymap/python/examples/`.

## Technical Context

Python ≥ 3.12, shiny `>=1.4.0` (lock: 1.5.0 + htmltools 0.6.0; PyPI latest, what
users get: 1.9.0 + htmltools 0.7.0, see research R5), pytest +
Playwright (`shiny.pytest.create_app_fixture`), uv. No new dependencies.

## Constitution Check

- I (input-first), II (geometry-agnostic), III (late serialization): untouched; the
  payload is built by today's functions at the same boundary. Pass.
- IV (no shims): `render_map` changes type (function → `Renderer`) with the same call
  forms; nothing renamed, no alias layer. Pass.
- V (minimal diffs): two classes, one more kind of `StillLife` builder, one CI job; registry and
  `update_map` untouched. Pass.
- VI (dependencies): none. Pass.
- VII (docs grow with the code): a new vignette with a runnable Express app, API
  reference entries, SPEC/PROPOSAL updated in the same PRs (table below). Pass.

Post-design re-check: same result.

## Review Focus

1. Core unchanged: every existing test passes without edits; a Core `@render_map`
   still reads the registry by ID; `wc.render_map` in Core still takes
   `output_map`'s wash (today's rule).
2. The `with` form reads only the settings handed to its renderer, never the registry
   (leak test, SC-002); the bare form's registry entry is written only at startup.
3. `OutputMapTags.__exit__` restores `sys.displayhook` on every path (exception
   included) and its error message names what the block takes.
4. `render_map` with and without parentheses, `Wash.render_map`, `@output(id=...)`,
   `Tag`/`TagList` pass-through, `None` → empty output.
5. The guard test fails if a render function inside a `with` block stops reaching the
   block (its negative fixture proves the check fires).

## Files

| File | Change | Task |
|---|---|---|
| `src/uicore/_render_map.py` | `RenderMap(render.ui)` with `auto_output_ui`, `transform`, `_settings()`; drop `_render_map()` | T001 |
| `src/uicore/_wash.py` | `WashResult.render_map` returns `RenderMap(fn, wash=self)`; `output_map` docstring gains the Express `with` form | T001 |
| `src/uicore/_output_map.py` | return `OutputMapTags` (context manager) | T001 |
| `tests/test_render_map.py` | unit: call forms, Tag pass-through, settings order | T001 |
| `tests/test_express.py`, `tests/apps/express_*.py` | guard test via public `shiny.express.wrap_express_app` (startup run hands settings to the renderer; negative fixture raises); integration: comparison app (SC-001), two-session leak test for `with`/bare/`ui.hold()` (SC-002), `@express.module` (SC-003), bare `@render_map` | T001 |
| `examples/app_express.py`, `docs/vignettes/express.qmd`, `docs/vignettes/index.qmd` | runnable Express app and its page | T001 |
| `dev/SPEC.md`, `dev/PROPOSAL.md` | the changes listed in spec.md except StillLife | T001 |
| `src/_stilllife.py`, `src/uicore/_render_map.py` | a `_MapRenderer` as the builder: call its function, draw with its output's settings; the renderer keeps the namespace it was defined in | T002 |
| `tests/test_stilllife.py`, `tests/test_express.py` | unit: matches what `@render_map` sends, errors; browser: Express and Core, two sessions, two modules, SVG download | T002 |
| `examples/app_express.py`, `docs/vignettes/express.qmd`, `dev/SPEC.md` | SVG download with `render.download_button`; SPEC StillLife note | T002 |
| `.github/workflows/python-ci.yml` | job `shiny-versions` (ubuntu, Python 3.12), matrix over the lower bound (`--with "shiny==1.4.0" --with "htmltools==0.6.0"`) and the latest (`--with "shiny==1.9.0"`, or the lock if it moves to 1.9.0): `uv run <with> pytest packages/shinymap/python/tests -m "unit or integration"` | T003 |
| `CHANGELOG.md` | 0.5.0 entry | T001, T002 |

`docs/_quarto.yml` already lists `render_map`, `output_map` and `StillLife`; their
docstrings carry the new forms. Check that the rendered reference shows them.

## Tasks (one PR each into `feature/008-express-support`)

- **T001** `RenderMap` + `with output_map` + docs page + guard and integration tests.
  The two classes depend on each other (the block checks for a `RenderMap`), so they
  go together.
- **T002** `StillLife(<render_map function>)` + the SVG download example. (The first
  try, `map=<what output_map() returns>` in #193, was closed on 2026-12-28: it still
  made the author write the `Map(...)` twice.)
- **T003** CI job on the lower bound and the latest shiny (SC-004). Whether the lock
  moves to shiny 1.9.0 + htmltools 0.7.0 is the maintainer's call (recommended, R5);
  T003 follows either way.

## Verification

Per task: `make lint-python`, `make format-python`, `make test`; T001/T002 also
`make docs` and the vignette renders with its code. T003: the new job is green on the
PR. Each PR body: what was run and its output.
