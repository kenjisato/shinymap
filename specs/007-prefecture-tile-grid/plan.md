# Prefecture Tile Grid Implementation Plan

**Goal:** `shinymapjp` returns Japan's 47 prefectures as a square or hexagon tile grid,
an `Outline` ready for `input_map` / `output_map`, with Japanese, English or no labels.

**Architecture:** One CSV table (code, names, column, row) is the layout for both
shapes; one function builds the `Outline` from it at call time. No generated geometry
file is committed, no build script, no new dependency. The grid is an ordinary outline,
so shinymap itself is not changed.

**Status:** Approved 2026-12-08.

**Spec:** [spec.md](spec.md). Approved layouts: square A
(<https://github.com/kenjisato/shinymap/issues/178#issuecomment-7487651222>) and
hexagon H (<https://github.com/kenjisato/shinymap/issues/178#issuecomment-7496489092>).
The mockup code that drew them is the starting point for the positions.

Paths: `jp/` = `packages/shinymapjp/python/`.

## Constitution Check

- I (input-first): the grid is shape data; values stay JIS codes. Pass.
- II (geometry-agnostic core): all of it lives in shinymapjp; shinymap is untouched. Pass.
- III (late serialization): builds a typed `Outline`; no payload code. Pass.
- V (minimal diffs): the files below, plus wiring shinymapjp into `make` and CI, which
  have only ever covered shinymap. Pass.
- VI (dependencies): none added. shinymapjp's `shinymap>=0.0.1` becomes `shinymap>=0.4`
  (the outline features used are 0.4's). Pass.
- VII (docs grow with the code): new docs page and quartodoc entry (below). Pass.

## Public API

See [contracts/api.md](contracts/api.md). In short:

```python
from shinymapjp import tile_grid
outline = tile_grid("square")            # or "hex"; labels="ja" (default) | "en" | None
```

## User decisions (2026-12-08)

- The function is `tile_grid(shape=...)`, `shape: Literal["square", "hex"] = "square"`;
  an unknown value raises `ValueError` listing the valid values.
- The docs page is in English, like the rest of the site.
- English labels and names keep the `japan` sample's macrons (`Hyōgo`, `Ōita`).

## Design decisions

1. **One table for both shapes.** H uses A's column and row for every prefecture
   (odd rows shifted half a cell), so one `(col, row)` per prefecture serves both. Rows
   are stored as in the mockups (Hokkaido on row 1): the hex shift depends on row parity,
   so renumbering rows would change H.
2. **CSV, not Python literals.** `jp/src/shinymapjp/data/prefectures.csv` with columns
   `code,name_ja,short_ja,name_en,col,row`: one row per prefecture, readable by the
   later R package (#176) without change. Read with the standard `csv` module via
   `importlib.resources`. hatchling packs it as package data by default.
3. **Names match the `japan` sample.** `name_ja` (`東京都`) and `name_en` (`Tokyo`,
   `Hyōgo`) are copied from `load_sample("japan").metadata["names"]`; a test keeps them
   equal (FR-006). `short_ja` drops 都・府・県 (北海道 stays).
4. **Geometry at call time.** Cell size 40 units, 2-unit gap.
   - Square: `rect` at `(col·40 + 1, row·40 + 1)`, 38×38.
   - Hex: pointy-top regular hexagon of width W = 40 and height H = 2W/√3, centre
     `x = (col + 0.5 + 0.5·(row mod 2))·W`, `y = row·¾H + H/2` (odd rows shifted right);
     drawn as `polygon`, inset 1 unit, points rounded to 2 decimals.
   - `viewBox` fits the cells; the gaps between islands are just empty cells.
   Building 47 shapes is instant, so there is nothing to cache or generate.
5. **Labels** are `text` elements `_label_<code>` in the `annotation` layer (not
   regions, not clickable: the first mockup confirmed a click on a label selects the
   cell). Centered, `font_family="sans-serif"`; font size shrinks with label length so
   English names such as `Kanagawa` fit a cell. English labels are `name_en` as is, macrons included (`Hyōgo`, `Ōita`). `labels=None` adds none.
6. **Metadata** (FR-010): `names` {`en`, `ja`}, `source` ("shinymapjp tile grid,
   self-drawn, no survey data"), `license` ("MIT"), `id_scheme` ("JIS X 0401"),
   `shape`.

## Files

| File | Change |
|---|---|
| `jp/src/shinymapjp/__init__.py` | export `tile_grid` |
| `jp/src/shinymapjp/_tile_grid.py` | new: read the table, build the outline |
| `jp/src/shinymapjp/data/prefectures.csv` | new: 47 rows (layout A) |
| `jp/tests/test_tile_grid.py` | new: unit tests (below) |
| `jp/tests/test_tile_grid_click.py` | new: one Playwright test |
| `jp/pyproject.toml` | `shinymap>=0.4`, description, pytest markers |
| `jp/README.md` | what the package has, MIT, self-drawn |
| `Makefile`, `.github/workflows/python-ci.yml` | run shinymapjp's tests, ruff and mypy too |
| `docs/vignettes/japan-tiles.qmd` | new page (below); linked from `maps.qmd` and `vignettes/index.qmd` |
| `docs/_figures.py` | the page's two pictures, drawn with `StillLife` |
| `docs/_quarto.yml` | API reference section for `shinymapjp.tile_grid` |

The JavaScript placeholder (`packages/shinymapjp/js`) is not touched. Version stays
0.0.1; publishing is a release step (spec Assumptions).

## Tests

Unit (`-m unit`), for both shapes unless noted:

- 47 regions, IDs exactly `"01"`–`"47"`, the same set as `load_sample("japan")`.
- One element per region; all cells the same area (within 0.01); no overlaps.
- FR-005 rules 1–3 with each shape's neighbour rule (square: 8 neighbours, so corners
  count; hex: the 6 edge neighbours of odd-row-shifted rows): no two islands touch, each
  island connected, each of the eight regions connected (Okinawa excepted).
- The table equals layout A (a literal copy of the approved positions in the test, so a
  position change shows up as a test diff).
- Names equal the `japan` sample's; metadata keys of FR-010.
- `labels="ja"` / `"en"` / `None`: 47 / 47 / 0 annotation texts, right strings.
- Unknown `shape` or `labels` → `ValueError` listing the valid values.

Integration (`-m integration`): an `input_map(mode="multiple")` on each shape; clicking
the Tokyo and Kagawa labels gives `("13", "37")`.

## Docs page

`docs/vignettes/japan-tiles.qmd` (English, like the rest of the site): install, a
copyable choropleth app (population by prefecture is already in the gallery's
`prefecture-population`; reuse those values), the hexagon variant, labels option, the
eight-region coloring as an example of `fill_color`, and a "Source and license" line
(self-drawn, no survey data, MIT). Pictures: square and hex, drawn by `_figures.py`.

## Verification

`make lint-python && make format-python && make test` (with shinymapjp added), then
`make docs` to see the page and the API entry render.

## Risks

- quartodoc is configured for one package (`package: shinymap`). A section with
  `package: shinymapjp` should work since the workspace installs it; if it does not, the
  fallback is listing the function as `shinymapjp.tile_grid` under the shinymap reference.
  Checked in the docs task.
