# Tasks: 009 True-shape prefecture map

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Contract:
[contracts/api.md](contracts/api.md). Each task is one `task/T00N-…` branch and one
PR into `feature/009-prefecture-outline`; T002 stacks on T001. Gates before review:
`make lint-python`, `make format-python`, `make test` (and `make docs` for T002).

Paths: `jp/` = `packages/shinymapjp/python/`.

---

## T001 [US1] `prefectures()`

**Files:** create `jp/src/shinymapjp/_prefectures.py`, `jp/tests/test_prefectures.py`;
modify `jp/src/shinymapjp/__init__.py` (export `prefectures`), `jp/README.md`.

- [X] Unit tests first: `prefectures().to_dict() == load_sample("japan").to_dict()`;
  two calls return distinct objects and changing one in place (its names, a region's
  elements) leaves the other as it was.
- [X] Run: fails. Implement `prefectures()` per plan decision 1: returns
  `load_sample("japan")`; docstring says true shapes from Natural Earth 1:10m (public
  domain), JIS X 0401 IDs, en/ja names, Okinawa inset frame, no labels (use
  `tile_grid()` for labels), with a doctest (count of main regions, a Japanese name).
- [X] Run: passes. README lists `prefectures()` next to `tile_grid()`.
- [X] Commit `feat(shinymapjp): prefectures(), the true-shape map (#76)`.

## T002 [US2] Docs page for both maps

**Files:** rename `docs/vignettes/japan-tiles.qmd` → `docs/vignettes/japan.qmd`;
modify `docs/vignettes/index.qmd`, `docs/vignettes/maps.qmd`, `docs/_figures.py`,
`docs/_quarto.yml`, `docs/objects.json` (regenerated).

- [X] `git mv` the page; title "Japan Prefecture Maps"; intro names both functions.
- [X] New section "True shapes": the population app with `prefectures()` in place of
  `tile_grid()` (the one changed line shown), its picture, and when to use which
  (true shapes for geography; tiles for comparing values and clicking small
  prefectures). Replace the `load_sample("japan")` swap sentence with `prefectures()`.
- [X] "Source and license": tile grid self-drawn, MIT; true shapes Natural Earth
  1:10m, public domain.
- [X] `_figures.py`: draw `prefectures.svg` with the same population colors.
- [X] Links in `vignettes/index.qmd` and `maps.qmd` point to `japan.qmd` with the new
  title; `_quarto.yml` shinymapjp section lists `prefectures`, desc "Japan prefecture
  maps".
- [X] `make docs`: page, picture and API entry render. PR body: the new picture on
  pr-assets.
- [X] Commit `docs: Japan prefecture maps page with prefectures() (#76)`.

## Parking Lot
