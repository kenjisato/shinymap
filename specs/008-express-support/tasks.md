# Tasks: 008 Shiny Express support

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Contract:
[contracts/api.md](contracts/api.md). Each task is one `task/T00N-…` branch and one PR
into `feature/008-express-support`. Gates before review: `make lint-python`,
`make format-python`, `make test` (T001/T002 also `make docs`). Do not change the
lock (`uv.lock`) in any task.

Paths: `src/` = `packages/shinymap/python/src/shinymap/`, `tests/` =
`packages/shinymap/python/tests/`, `examples/` = `packages/shinymap/python/examples/`.

---

## T001 `RenderMap` and `with output_map` (US1, US2, US3, US5, US6)

**Files:** modify `src/uicore/_render_map.py`, `src/uicore/_wash.py`,
`src/uicore/_output_map.py`, `tests/test_render_map.py`, `dev/SPEC.md`,
`dev/PROPOSAL.md`, `docs/vignettes/index.qmd`, `CHANGELOG.md`; create
`tests/test_express.py`, `tests/apps/express_*.py`, `examples/app_express.py`,
`docs/vignettes/express.qmd`.

`RenderMap(shiny.render.ui)` in `_render_map.py`: `__init__(self, _fn=None, *,
wash)`; `auto_output_ui(**kwargs)` → `self._wash.output_map(self.output_id,
**kwargs)`; `_settings()` → the dict a `with` block gave it, else
`_static_map_params.get(resolve_id(self.output_id))`, else `{"wash_config":
wash.config}` (mode defaults to `Display()` where the payload is built, as today);
`transform(value)`: `Tag`/`TagList` → `super().transform(value)`; a `MapBuilder` →
today's `_build_payload` + mode + `_render_map_ui`, then `super().transform(tag)`;
anything else → `TypeError` (today's message). Remove `_render_map()`.
`WashResult.render_map(fn=None)` returns `RenderMap(fn, wash=self)` /
`RenderMap(wash=self)`. `_output_map` returns `OutputMapTags(TagList)` carrying the
`static_params` it builds (registry write unchanged), with `__enter__`/`__exit__` per
plan.md (displayhook capture; exactly one `RenderMap` whose `output_id == id`, else
`TypeError` naming what the block takes; restore the hook on every path; display
`TagList(*self)` once).

- [X] Unit tests in `tests/test_render_map.py`: `render_map`, `render_map()`,
  `Wash().render_map` give a `RenderMap`; settings order (block > registry > wash);
  `auto_output_ui()` returns the `output_map` container for its ID.
- [X] Guard tests in `tests/test_express.py` (unit, research R6): fixture apps built
  with `shiny.express.wrap_express_app(path)`; the `with` block's renderer gets the
  block's settings (record it through a small helper module the fixture imports);
  negative fixtures: no render function, a render function with another name, an
  extra element → the block's `TypeError`.
- [X] Integration tests in `tests/test_express.py` (`create_app_fixture`, one app per
  case under `tests/apps/`): the comparison app in the `with` form (one `#result`,
  320px container, input pick colors orange, click sets `input.result_click()`)
  (SC-001); bare `@render_map` draws with `Map(outline)`; `@express.module` with two
  instances (SC-003); two-session leak test for `with`, bare (via `output_args`) and
  `ui.hold()` forms, the last asserting today's leak (SC-002); no browser console
  errors.
- [X] Run: tests fail. Implement. Run: they pass, and every existing test passes
  without edits (SC-006).
- [X] `examples/app_express.py` (the comparison app minus the download, which T002
  adds) and `docs/vignettes/express.qmd` ("Shiny Express": the app, the `with` form,
  the bare fallback with `output_args(height=)`, a note that `ui.hold()` still works
  but is not the way); link it from `docs/vignettes/index.qmd`. `output_map` and
  `render_map` docstrings gain the Express form; check the API reference renders it.
- [X] `dev/SPEC.md` and `dev/PROPOSAL.md`: the changes listed in spec.md, except the
  StillLife and registry notes (T002). `CHANGELOG.md` 0.5.0: Express support.
- [X] Gates; commit `feat: Shiny Express support: with output_map(...) and render_map as a Renderer (#177)`.
- [X] Sync with dev (2026-12-27): dev made `render_map` a `Renderer` (`_MapRenderer`,
  #245) and keeps `output_map()` settings per session or page (#71, #243). T001 now
  adds `wash=` and `auto_output_ui()` to dev's `_MapRenderer` instead of its own
  `RenderMap`, and the block no longer hands settings to the renderer (it reads them
  with `settings_for()`); the `ui.hold()` two-session test now expects each session's
  own settings.

## T002 `StillLife(map=)` (US4)

**Files:** modify `src/_stilllife.py`, `src/uicore/_output_map.py`, `src/uicore/_wash.py`,
`tests/test_stilllife.py`, `tests/apps/`,
`tests/test_express.py`, `examples/app_express.py`, `docs/vignettes/express.qmd`,
`dev/SPEC.md`, `CHANGELOG.md`.

- [X] Unit tests: `StillLife(Map(...), map=out)` uses the settings of the
  `output_map()` call `out` (outline, mode, wash, `aes`), not the registry, and
  matches `StillLife(..., map_id=...)` for the same Core output;
  `with output_map(...) as out:` binds that object in Express;
  `map=` with `map_id=` or `wash=`, or with a `Wash.build()` builder →
  `ValueError`; `map=` given the `@render_map` function → `TypeError`.
- [X] Implement `map=` in `StillLife.__init__` and `OutputMapTags.__enter__`
  returning itself (docstrings of `StillLife` and `output_map` with the `as out`
  form). The earlier `map=<render_map function>` form is removed (maintainer,
  2026-12-13).
- [X] Integration test without a download: an Express app
  (`with output_map(...) as out`, `tests/apps/express_stilllife.py`) and a Core app
  (`out = output_map(...)` in a static UI, `tests/apps/app_stilllife_core.py`) show
  whether `StillLife(picture(), map=out).to_svg()` has the picked color.
- [ ] Add the SVG download to `examples/app_express.py` and the vignette with
  `render.download_button`, after #187 and the lock PR #188 are merged (the locked
  shiny 1.5.0 has no `render.download_button`); integration test: the downloaded SVG
  has the picked color.
- [X] `dev/SPEC.md`: StillLife `map=` and the registry note. `CHANGELOG.md`.
- [X] Gates; commit `feat: StillLife(map=out) reads that output_map's settings (#177)`.

## T003 CI on the shiny floor and 1.9.0 (SC-004)

**Files:** modify `.github/workflows/python-ci.yml`.

- [ ] Job `shiny-versions` (ubuntu-latest, Python 3.12) with a matrix of the floor
  set by #187 (`--with "shiny==<floor>"`, plus `--with "htmltools==0.6.0"` if that
  shiny allows htmltools 0.7.0; research R5) and `--with "shiny==1.9.0"`. If #187 is
  not merged when T003 starts, ask before choosing the floor:
  `uv sync --all-packages --all-extras`, `uv run playwright install chromium`,
  `uv run <with> pytest packages/shinymap/python/tests -m "unit or integration"`.
- [ ] Locally run both commands and report their results in the PR; the job is green
  on the PR.
- [ ] Commit `ci: test on the shiny floor and 1.9.0`.

## Dependencies

T001 → T002 (needs `RenderMap._settings()`); T003 is independent but meaningful after
T001 (the Express tests). MVP: T001.

## Parking Lot

- shiny 1.9.0 deprecations (`render.download`, `ui.output_text_verbatim()`) in
  examples and the sketch kit, and the new shiny floor: #187.
- Lock move to shiny 1.9.0 + htmltools 0.7.0: undecided (research R5).
