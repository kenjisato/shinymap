# Tasks: 011 Map legend

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Contract:
[contracts/api.md](contracts/api.md). Research: [research.md](research.md). Each task is
one `task/T00N-…` branch and one PR into `feature/011-legend`; each stacks on the one
before. Gates before review: `make lint-python`, `make format-python`, `make test`
(and `make docs-python` for T003).

Paths: `py/` = `packages/shinymap/python/src/shinymap/`, `tests/` =
`packages/shinymap/python/tests/`.

---

## T001 [US1, US2] `Legend` for color scales

**Files:** create `py/_legend.py`, `tests/test_legend.py`; modify
`py/aes/color/scale.py`, `py/_map.py`, `py/uicore/_wash.py`, `py/uicore/_output_map.py`,
`py/uicore/_render_map.py`, `py/_stilllife.py`, `py/__init__.py`, `py/ui/__init__.py`,
`dev/SPEC.md`, `docs/_quarto.yml`, `docs/objects.json`.

- [X] Scale results (plan decision 2): the four `scale_*` return a private `dict`
  subclass that also holds the scale (kind, palette or low/mid/high colors, range or
  midpoint, category-to-color mapping, neutral color, whether a region got it).
  Signatures and every dict use unchanged; `scale_sequential` and `scale_continuous`
  share one interpolation helper so the strip and the map use the same colors.
- [X] `Legend` (contract, revised 2026-12-16: no colors argument): validation of
  `labels`, `side`; entries per plan
  decision 5 (7-square strip with default round ticks or `labels=`, diverging strip
  with the midpoint labeled, one entry per category in the scale's order, "no data"
  square); layout per plan decision 6 into `Rect`/`Text` regions `_legend*` in the
  `annotation` layer, a grown viewBox, and one aes entry per legend region.
- [X] `MapBuilder.with_fill_color()` keeps the scale of a `scale_*` result; two
  different scales raise `ValueError`; the legend is built from each draw's scale, so
  an `output_map` legend follows every redraw. No scale raises `ValueError`.
- [X] Wiring (plan decision 7): `Map(legend=)` / `MapBuilder.with_legend()`,
  `output_map(legend=)` (static, replaced by `Map(legend=)`), `Wash.build(legend=)`.
  One function lays the legend out for `_build_payload` and for `StillLife`. Legend
  regions are added after the #169 name checks, so they never warn or raise. Legend IDs
  take one more `_` in front while an outline ID starts with the prefix, so they never
  collide with the author's and never raise.
- [X] `StillLife` draws non-interactive layers (underlay, overlay, annotation) with the
  base look only, as the JS components do, so an `aes.Indexed` mode never recolors a
  legend square.
- [X] Tests (unit), the color-scale half of the plan's Tests list: square looks equal
  the map's looks for each scale (SC-002); boxes outside the map's viewBox on the Japan
  sample map and a municipality map, same proportions (SC-003); default ticks;
  `labels=`; "no data"; `side="bottom"`; errors (no scale, two scales with a legend; two scales without one draw as before); an
  `output_map` legend following redraws with other scales; no warning from #169's checks;
  payload without `legend=` unchanged (SC-004); `Map(legend=)` replaces
  `output_map(legend=)`.
- [X] dev/SPEC.md: Color Scaling Utilities (results carry the scale), new "Legend"
  subsection for color scales. API reference lists `Legend` (docstring with a doctest);
  `make docs-python` regenerates `objects.json` (constitution VII; the vignette is T003).
- [X] PR body pictures on pr-assets (`124/`): population map with its legend (right
  and bottom), a category map, a municipality map with the same call.
- [X] Commit `feat: Legend for color scales (#124)`.

## T002 [US3] `Legend` for modes

**Files:** modify `py/_legend.py`, `py/_swatches.py`, `py/mode.py`, `py/aes/_core.py`, `py/uicore/_wash.py`
(`input_map(legend=)`), `py/uicore/_input_map.py`, `tests/test_legend.py`,
`tests/apps/app_renderer_parity.py`, `tests/test_renderer_parity.py`, `dev/SPEC.md`.

- [X] `Legend()` on a map with no scale in `fill_color=`: one square per value from `mode._values`, shared with swatches (0, 1, …,
  "≥ k", k = `max_count` or the last Indexed entry), each with the resolved look of a region with that value (plan decision 4),
  `labels=[...]` renames them in order. On `input_map` and on `output_map` with a
  `Display(aes=aes.Indexed(...))` mode.
- [X] Errors: neither a scale nor a mode with looks (`Display` without an Indexed
  look, or no mode), with one message naming both ways out; a label list longer than
  the values; labels of the wrong type.
- [X] Legend regions never appear in `input.<id>()`, also with `raw=True` in Single
  mode (the JS replaces the whole count map on a click there: check, and fix if the
  legend's keys appear).
- [X] Tests (unit): Count (unlimited, ends with "≥ n"), Cycle with names, Multiple;
  square looks equal `StillLife` looks of a region with that value (SC-002).
  Renderer-parity scenario with a legend (JS and `StillLife` draw the same).
- [X] dev/SPEC.md "Legend": the mode case.
- [X] PR body pictures: a Count input and a Cycle input with names.
- [X] Commit `feat: Legend for Count and Cycle inputs (#124)`.

## T003 Docs, gallery, CHANGELOG

**Files:** modify `docs/vignettes/aesthetics.qmd`, `docs/_gallery.py`,
`packages/shinymap/python/examples/gallery/prefecture-population/app.py`,
`docs/vignettes/japan.qmd`, `docs/_figures.py`,
`CHANGELOG.md`.

- [X] "Legends" section on the aesthetics page: the three cases, runnable, each with a
  picture (FR-011); what the reader sees, not how it is built.
- [X] Gallery population app and the Japan page's population example get a legend by
  one added argument (SC-001).
- [X] CHANGELOG: Unreleased, Added.
- [X] Commit `docs: map legends (#124)`.

## Parking Lot
