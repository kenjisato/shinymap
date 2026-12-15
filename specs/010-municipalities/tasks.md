# Tasks: 010 Municipality maps

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Contract:
[contracts/api.md](contracts/api.md). Research: [research.md](research.md). Each task is
one `task/T00N-…` branch and one PR into `feature/010-municipalities`; each stacks on
the one before. Gates before review: `make lint-python`, `make format-python`,
`make test` (and `make docs` for T003).

Paths: `jp/` = `packages/shinymapjp/python/`.

---

## T001 [US1, US2] Build script and data

**Files:** create `scripts/municipalities/build.sh`, `scripts/municipalities/finish.py`,
`jp/src/shinymapjp/data/municipalities/` (`<PP>.json` ×47, `13_inset.json`,
`46_inset.json`, `47_inset.json`, `index.csv`, `NOTICE.md`),
`scripts/municipalities/SHA256SUMS`,
`jp/LICENSES/CC-BY-4.0.txt`, `jp/tests/test_municipality_data.py`; modify `Makefile`
(`municipalities` target), `.gitignore` (`scripts/municipalities/.cache/`),
`jp/pyproject.toml` (`license = "MIT AND CC-BY-4.0"`, `license-files`, data in the
wheel).

- [X] `build.sh` per plan decision 1: download the 47 zips into the cache, check the
  SHA-256 list committed in the script, one mapshaper run (merge, drop `*000`,
  dissolve, Japan LCC, `interval=100`, `svg-scale=1000`, 2 decimals), and `index.csv`
  from the attributes. mapshaper 0.8.13 through `npx`, as `scripts/sample_maps/`.
- [X] `finish.py`: split by prefecture into outlines with names and the contract's
  metadata (plan decisions 6, 8); build `13/46/47_inset.json` with the island groups of
  plan decision 4 (Tokyo inset clips Minamitorishima and Okinotorishima); validate
  (IDs vs `index.csv`, the frame-overlap rule) and fail loudly.
- [X] `NOTICE.md`: FR-005 credit, processing done, accuracy note (FR-006), island
  handling, CC BY 4.0. License text and `pyproject.toml` per plan decision 8.
- [X] Tests (unit): every file's IDs equal `index.csv` for its prefecture; the inset
  files pass `finish.py`'s validation; neighboring files share border coordinates
  (Kinki: joined map has 245 regions, no gaps at a sampled shared border); data folder
  under 8 MB; built wheel lists NOTICE and the license text.
- [X] `make municipalities` twice gives identical files.
- [X] PR body pictures on pr-assets: Osaka, Hokkaido, Kinki together, Tokyo in three
  placements, Kagoshima and Okinawa insets.
- [X] Commit `feat(shinymapjp): municipality data from N03 2026 (#76)`.

## T002 [US1, US2, US3] `municipalities()`

**Files:** create `jp/src/shinymapjp/_municipalities.py`,
`jp/tests/test_municipalities.py`; modify `jp/src/shinymapjp/__init__.py` (export),
`jp/README.md`.

- [X] Unit tests first, the plan's Tests list: single and list `pref`, `distant_islands`
  values and the list-with-inset error, bad input, metadata keys and credit, distinct
  objects, `municipalities("27").viewbox()` inside the Kinki map's viewBox.
- [X] Run: fails. Implement per plan decisions 5 and 9 and the contract; docstring with
  a doctest (Osaka's count, `"27128"` name) and the credit and accuracy note.
- [X] Run: passes. README: the function, the credit, the data license.
- [X] Commit `feat(shinymapjp): municipalities() (#76)`.

## T003 [US1] Whole cities (`wards=`)

**Files:** modify `scripts/municipalities/build.sh`, `scripts/municipalities/finish.py`,
`jp/src/shinymapjp/data/municipalities/` (all `<PP>.json`, new `<PP>_wholes.json`,
`NOTICE.md`), `jp/src/shinymapjp/_municipalities.py`, both test files, `jp/README.md`.

- [X] Build per plan decision 11: dissolve a copy of the wards by parent after
  simplify; the 21-row parent table (codes and names checked on e-Stat 2026-12-15);
  `metadata["wards"]`; `<PP>_wholes.json`; validation fails on a missing or unused
  parent. `make municipalities` twice gives identical files.
- [X] `wards=` in the loader and docstring; NOTICE says whole cities are dissolved
  wards. Tests: the plan's `wards` list.
- [X] PR body picture on pr-assets: Osaka with `"all"` and `"special"`, Tokyo with
  `"none"`.
- [X] Commit `feat(shinymapjp): whole designated cities and 特別区部 (#76)`.

## T004 [US2] Insets in a list

Spec FR-011 (amended 2026-12-15), plan decisions 4 and 5. `distant_islands="inset"` works with a
list; only Tokyo's groups move, to a second placement south of the Boso Peninsula.
Kagoshima's and Okinawa's stay in place in a list.

- [X] Tests first: Kanto (`08`–`14`) with `"inset"`: same IDs as `"in_place"`, one
  `_inset_frames` overlay with a frame per Tokyo group, each frame clear of the boxes of
  regions outside its group. Kyushu with Okinawa (`40`–`47`): `"inset"` equals `"in_place"`.
- [X] `finish.py`: list placement for 13, `13_inset_list.json`; its frames checked against
  all of Japan.
- [X] Loader and docstring; README if it mentions the error.
- [X] PR body picture on pr-assets: Kanto with `"inset"`.
- [X] Commit `feat(shinymapjp): island insets in a map of several prefectures (#76)`.

## T005 [US4] Docs

**Files:** modify `docs/vignettes/japan.qmd`, `docs/_figures.py`, `docs/_quarto.yml`,
`docs/objects.json` (regenerated), `CHANGELOG.md`.

- [ ] "Municipalities" section: runnable Osaka example and picture; the Kinki map
  with the zoom to one prefecture (`view_box=municipalities("27").viewbox()`); the
  drill-down app (`prefectures()` → click → `municipalities(code)` in `@render_map`,
  a Back button); Tokyo's three placements; `wards=` with an e-Stat table; the credit
  line and the accuracy note.
- [ ] `_figures.py` draws the pictures; `_quarto.yml` lists `municipalities`.
- [ ] CHANGELOG Unreleased: Added.
- [ ] `make docs`: page, pictures and API entry render. PR body: pictures on pr-assets.
- [ ] Commit `docs: municipality maps on the Japan maps page (#76)`.

## Parking Lot

- Legend for continuous color scales (#124, new spec 011): the student app needs it;
  in or after 0.5.0 by the user's decision after T002.
- Municipal mergers and older editions (#210).
