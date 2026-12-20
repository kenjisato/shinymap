# Tasks: 012 N03 prefecture outlines

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Contract:
[contracts/api.md](contracts/api.md). Each task is one `task/T00N-…` branch and one PR
into `feature/012-n03-prefectures`; each stacks on the one before. Gates before review:
`make lint-python`, `make format-python`, `make test` (and `make docs` for T001, T004).

Paths: `jp/` = `packages/shinymapjp/python/`.

---

## T001 [US1–US3 prerequisite] Rebuild the municipality data at 200 m

**Files:** modify `scripts/municipalities/build.sh`,
`jp/src/shinymapjp/data/municipalities/*` (regenerated), `NOTICE.md`,
`jp/tests/test_municipality_data.py`, `jp/tests/test_municipalities.py`,
`jp/src/shinymapjp/_municipalities.py` (doctest numbers only),
`specs/010-municipalities/plan.md`. The docs pictures are git-ignored; `make docs`
redraws them.

- [X] `interval=200` in `build.sh` (plan decision 1); `make municipalities`; `finish.py`
  validation passes (insets and frames clear), or adjust `INSETS` and say why.
- [X] Update numbers tied to 100 m in tests and doctests; IDs, wards and groups unchanged.
- [X] NOTICE: "200 m tolerance"; spec 010 plan decision 1 and decision 10 (size) amended,
  pointing to this spec.
- [X] Data folder size measured and stated in the PR; `make municipalities` twice gives
  identical files; `make docs` regenerates the pictures.
- [X] PR pictures on pr-assets: the docs' Osaka, Tokyo inset and Kyushu pictures, before
  and after.

## T002 [US1, US2, US3] Prefecture parts in the build

**Files:** modify `scripts/municipalities/build.sh`, `scripts/municipalities/finish.py`;
create `jp/src/shinymapjp/data/municipalities/prefectures.json`,
`prefectures_inset.json`, `prefectures_inset_list.json`; modify
`jp/tests/test_municipality_data.py`.

- [X] Tests first: the three files exist; part IDs are `<code>` or `<code>:<group>`;
  every prefecture border vertex is among its municipalities' vertices (SC-002, a
  sample incl. 13 and 46); moved parts match the moved municipalities' boxes; frames
  equal the municipality files' frames; data folder under 8 MB.
- [X] `finish.py --groups-json` and the prefecture dissolve in `build.sh` (plan
  decision 2); moves, the Minamitorishima clip and the files in `finish.py` (plan
  decisions 3, 4); validation fails loudly.
- [X] `make municipalities` twice gives identical files.

## T003 [US1, US2, US3] `prefectures(source="n03")`

**Files:** modify `jp/src/shinymapjp/_prefectures.py`, `jp/README.md`; create or
modify `jp/tests/test_prefectures.py`.

- [X] Tests first (plan Tests): view boxes equal `municipalities()` for all 47 codes ×
  three `distant_islands` values and for the lists (Kinki, Kyushu+Okinawa, Kanto, all
  47); one region per code, no part IDs; `"omit"` keeps 13 without its islands;
  metadata keys and credit; `"en"`/`"ja"` names; NE default unchanged; NE with `pref` or
  `distant_islands` raises; bad codes raise as `municipalities()`; distinct objects.
- [X] Implement per plan decisions 5, 6 and the contract; docstring with a runnable
  example.
- [X] README: `source="n03"`, its credit and license.

## T004 [US1, US2] Docs

**Files:** modify `docs/vignettes/japan.qmd`, `docs/_figures.py`, `docs/objects.json`
(regenerated), `CHANGELOG.md`, `dev/SPEC.md`.

- [X] Japan page: Kyushu by prefecture cropped as the Kyushu municipality map;
  prefecture borders drawn over Kinki's municipalities; when to use which `source`;
  credit. Runnable examples and pictures.
- [X] CHANGELOG Unreleased: Added (`source="n03"`). No Changed entry for 200 m:
  `municipalities()` is itself unreleased.
- [X] dev/SPEC.md shinymapjp line mentions the N03 prefecture outlines.
- [X] `make docs`; PR pictures on pr-assets.
