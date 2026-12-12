# Tasks: 007 Prefecture tile grid

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Contract:
[contracts/api.md](contracts/api.md). Each task is one `task/T00N-…` branch and one
PR into `feature/007-prefecture-tile-grid`; T002–T005 stack on the one before. Gates
before review: `make lint-python`, `make format-python`, `make test` (and `make docs`
for T005).

Paths: `jp/` = `packages/shinymapjp/python/`. Positions: the mockup code in the #178
comments (layout A; H uses the same table).

---

## T001 Wire shinymapjp into make and CI

**Files:** `Makefile` (`test`, `lint-python`, `format-python`, `check-python`),
`.github/workflows/python-ci.yml`, `jp/pyproject.toml`, create `jp/tests/__init__.py`
and `jp/tests/test_package.py`.

- [X] `jp/pyproject.toml`: dependency `shinymap>=0.4`; description "Japan prefecture
  tile grids for shinymap"; `[tool.pytest.ini_options]` with the same `unit` /
  `integration` markers and `--strict-markers` as shinymap's.
- [X] `test_package.py` (unit): `shinymapjp.__version__` is a string (smoke test so the
  new test path runs).
- [X] `make test`, `lint-python`, `format-python`, `check-python` and the CI unit /
  integration / ruff / format / mypy steps also cover `packages/shinymapjp/python`
  (`mypy packages/shinymapjp/python/src`).
- [X] Run the gates; they pass with the new paths.
- [X] Commit `build: run shinymapjp's tests and checks in make and CI`.

## T002 [US1] Square tile grid with labels

**Files:** create `jp/src/shinymapjp/data/prefectures.csv`,
`jp/src/shinymapjp/_tile_grid.py`, `jp/tests/test_tile_grid.py`; modify
`jp/src/shinymapjp/__init__.py` (export `tile_grid`).

- [X] CSV `code,name_ja,short_ja,name_en,col,row`, 47 rows in code order: names from
  `load_sample("japan").metadata["names"]`, `short_ja` without 都/府/県 (北海道 stays),
  `col,row` = layout A exactly as in the mockup (Hokkaido `(12, 1)`, columns shifted
  so the minimum is 0 — keep each row number as it is, since hex parity depends on it).
- [X] Unit tests first (square only): IDs `"01"`–`"47"` equal the `japan` sample's;
  one element per region, all rect areas equal, no overlaps; FR-005 rules 1–3 with 8
  neighbours (corners count); positions equal a literal copy of layout A; names equal
  the sample's; metadata keys (`viewBox`, `names`, `source`, `license`="MIT",
  `id_scheme`="JIS X 0401", `shape`); `labels="ja"`/`"en"`/`None` give 47/47/0 texts
  in the annotation layer with the right strings (`東京`, `Hyōgo`); unknown `shape` or
  `labels` → `ValueError` naming the valid values; two calls return distinct objects.
- [X] Run: fails. Implement `tile_grid` per plan decisions 4–6 (square branch only;
  `shape="hex"` may raise `NotImplementedError` until T003). Docstring with a doctest
  (`len(...)`, a name); add `packages/shinymapjp/python/src/shinymapjp` to `make test-doctest`
  (T001 left it out: with no doctest yet pytest exits 5).
- [X] Run: passes. PR body: StillLife picture of the square grid (8-region colors)
  on pr-assets.
- [X] Commit `feat(shinymapjp): square prefecture tile grid (#178)`.

## T003 [US3] Hexagon tile grid

**Files:** `jp/src/shinymapjp/_tile_grid.py`, `jp/tests/test_tile_grid.py`.

- [X] Parametrize the T002 tests over both shapes; the hex neighbour rule is the six
  edge neighbours with odd rows shifted right; areas compared per polygon (shoelace).
- [X] Run: hex fails. Implement the hex branch (plan decision 4). Run: passes.
- [X] PR body: StillLife pictures, square and hex side by side.
- [X] Commit `feat(shinymapjp): hexagon tile grid (#178)`.

## T004 [US2] Clicking a label selects the prefecture

**Files:** create `jp/tests/test_tile_grid_click.py`, `jp/tests/apps/app_tile_grid.py`,
`jp/tests/conftest.py` (a fixture that runs a Shiny app on a free port, as in
`packages/shinymap/python/tests/conftest.py`).

- [X] App: `input_map(mode="multiple")` on each shape, value shown in text outputs.
- [X] Test (integration, both shapes): click the centre of Tokyo's and Kagawa's cells
  (where the labels are) → value `("13", "37")`.
- [X] Run: passes (labels are annotation, so it should pass without code changes; if
  not, stop and report).
- [X] Commit `test(shinymapjp): clicking a tile's label selects it (#178)`.

## T005 [US4] Docs page, API reference, README

**Files:** create `docs/vignettes/japan-tiles.qmd`; modify `docs/_figures.py`,
`docs/_quarto.yml`, `docs/vignettes/maps.qmd`, `docs/vignettes/index.qmd`,
`jp/README.md`.

- [X] Page (English): install; a copyable choropleth app with the population values of
  `examples/gallery/prefecture-population` on `tile_grid()`; `shape="hex"`; `labels=`;
  "Source and license" (self-drawn, no survey data, MIT); one sentence that Japanese
  labels need a font with Japanese glyphs in static exports.
- [X] `_figures.py`: `tile-grid-square.svg`, `tile-grid-hex.svg` (8-region colors).
- [X] `_quarto.yml`: API section for `shinymapjp.tile_grid` (try a section with
  `package: shinymapjp`; fall back as the plan's Risks says).
- [X] Link the page from `maps.qmd` (Sample maps) and `vignettes/index.qmd`.
- [X] README: what the package has, self-drawn, MIT.
- [X] `make docs`: the page renders with both pictures; the API entry shows the docstring.
- [X] Commit `docs: Japan prefecture tile grid page (#178)`.

---

## Parking Lot

- shinymap ships no `py.typed` marker, so mypy treats it as untyped in shinymapjp
  (and in users' code). shinymapjp's mypy config ignores it for now (T002).
  Resolved in 0.4.1: shinymap ships `py.typed`, and the override is gone.
- Labels are black; on the darkest fills of a sequential palette they become hard to
  read. The docs example uses `SEQUENTIAL_BLUE[:5]` (T005). A per-cell label color
  (white on dark cells) would need an API decision.
- The docs page says `pip install shinymapjp`, which works only once shinymapjp is
  published (a release step).
