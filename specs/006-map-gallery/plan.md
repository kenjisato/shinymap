# Map Gallery Implementation Plan

**Goal:** Two map apps at the end of the docs Gallery: `park-finder` (click-to-filter
on `us_states`) and `prefecture-population` (choropleth on `japan`).

**Architecture:** No new machinery. Each app is a directory under
`examples/gallery/<name>/` like 004's apps; `docs/_gallery.py` gains one `PICTURES`
entry per app (its order is the page order, so the map apps go last) and one intro
sentence. Tests extend `tests/test_gallery.py`.

**Spec:** [spec.md](spec.md). Builds on [004](../004-gallery/plan.md) (Gallery
machinery, its "As built" notes in `tasks.md`) and 003 (`load_sample()`).

Paths: `examples/` = `packages/shinymap/python/examples/`,
`tests/` = `packages/shinymap/python/tests/`.

## Constitution Check

- II (geometry-agnostic): the sample maps are shape data the core already ships; the
  apps add no geographic logic. Pass.
- V (minimal diffs): only the files below. Pass.
- VI (dependencies): none added; apps need only `pip install shinymap`. Pass.
- VII (docs grow with the code): no API change; the apps are docs examples. Pass.

## Global Constraints

- 004's app rules: single `app.py`, English comments, module docstring first (title
  line `Name: summary`, then `Run: shiny run app.py`), `requirements.txt` = `shinymap`,
  no work at import time beyond building the outline and constants.
- Outline and anything the picture needs in module-level variables:
  `park-finder` → `states` (the outline) and its wash/aes if it sets one;
  `prefecture-population` → `japan` and a module-level `colors` dict (region ID →
  color) that both `@render_map` and the picture use.
- Data inline as Python literals, with the source cited in the docstring:
  - Parks: name → tuple of USPS codes, from the National Park Service list of
    national parks. All 63 or a subset of ≥ 15; include multi-state parks
    (Yellowstone WY/MT/ID, Great Smoky Mountains NC/TN, Death Valley CA/NV).
  - Population: JIS code → people, 2020 Census of Japan (Statistics Bureau of
    Japan, 令和2年国勢調査), rounded to thousands. Check every value against the
    official table; the 47 values must sum to about 126,146 thousand (the national
    total). Display uses the outline's `metadata["names"]["en"]` / `["ja"]`.
- Region clicks in tests go by drawing order (the DOM has no region IDs, 004 As
  built). Each region of these maps is one path, drawn in outline key order, so the
  test takes the index from `list(load_sample(name).main_regions()).index(<id>)`;
  verify this once against the rendered page before relying on it.

## Review Focus

1. `park-finder` with nothing selected lists every park, not an empty table.
2. A multi-state park appears when any one of its states is clicked.
3. `prefecture-population`: `colors` has all 47 prefecture IDs (no gray region); a
   unit check in the test compares its keys to `main_regions()`.
4. Population values match the census table (sum check above, plus spot checks of
   Tokyo, Tottori, Osaka).
5. The intro still reads as "not only maps" first; the new sentence only points to
   the last two apps.

## Files

| File | Change | Task |
|---|---|---|
| `examples/gallery/park-finder/{app.py,requirements.txt}` | new app | T001 |
| `docs/_gallery.py` | `PICTURES["park-finder"]` (a few states selected, e.g. `CA`, `UT`); intro sentence | T001 |
| `tests/test_gallery.py` | `test_park_finder_filters_by_state`; add the app to the no-browser-errors list | T001 |
| `examples/gallery/prefecture-population/{app.py,requirements.txt}` | new app | T002 |
| `docs/_gallery.py` | `PICTURES["prefecture-population"]`: `StillLife(Map(fill_color=g["colors"]), map_id=...)` as the flowchart entry does | T002 |
| `tests/test_gallery.py` | `test_prefecture_population_click_shows_value`, the 47-key check; no-errors list | T002 |

`tests/test_examples.py` already imports every `gallery/*/app.py`; nothing to change.

## Verification

Per task: `make lint-python`, `make format-python`, `make test`, `make docs`; then
`docs/_site/gallery.html` shows the app last with picture, link and code, and
`grep -c "<app title>" docs/_site/llms-full.txt` ≥ 1. Report the rendered picture
`docs/images/generated/gallery-<name>.svg` in the PR.
