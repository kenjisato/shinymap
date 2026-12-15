# N03 Prefecture Outlines Implementation Plan

**Goal:** `shinymapjp.prefectures(pref=None, *, source="n03", distant_islands="inset")` returns prefecture outlines dissolved from N03 in the same run as the municipality maps, so borders and view boxes match `municipalities()` for the same codes. All N03 data moves from 100 m to 200 m simplification to stay under 8 MB.

**Architecture:** As spec 010: the maintainer build (`scripts/municipalities/`) makes every file once; the package ships JSON and a loader. mapshaper dissolves the simplified municipalities by prefecture, keeping each distant island group as its own part; `finish.py` moves those parts with the same transforms as the municipality insets. shinymap itself is not changed.

**Status:** Approved 2026-12-15.

**Spec:** [spec.md](spec.md). API: [contracts/api.md](contracts/api.md). Measurements: #223 comment of 2026-12-15 (sizes at 100/200/300 m, comparison pictures).

Paths: `jp/` = `packages/shinymapjp/python/`.

## Constitution Check

- II (geometry-agnostic core): all of it lives in shinymapjp. Pass.
- IV (no shims): `prefectures()` keeps its default behavior; the new arguments are additions. Pass.
- V (minimal diffs): build flags, one more output layer, a loader branch, docs. Pass.
- VI (dependencies): none added. Pass.
- VII (docs): Japan page section, API entry, README. Pass.

## Design decisions

1. **200 m for everything (FR-009, SC-003).** `build.sh` changes `interval=100` to `interval=200`; every municipality, wholes and inset file is regenerated. Measured on 2026-12-15: municipalities 5.9 → 3.4 MB of SVG, prefecture outlines 0.8 MB, so the data folder drops from 6.8 MB to about 4.8 MB. Spec 010 plan decision 1 and NOTICE ("100 m tolerance") are amended in the same task. The inset positions (`INSETS`, `INSETS_IN_A_LIST`) depend on boxes, not detail; `finish.py`'s frame checks confirm them on the new data.
2. **Dissolve with island groups apart.** A prefecture region must not show borders between its municipalities, but its distant island groups must move like the municipality insets. So mapshaper dissolves by a key: the prefecture code, or `<code>:<group>` for a municipality in a distant island group. The group codes live once in `finish.py` (`ISLAND_GROUPS`); `build.sh` first runs `finish.py --groups-json` and uses the mapping in mapshaper's key expression. The dissolve runs after `-simplify`, as for the wholes, so prefecture borders reuse the municipalities' vertices (FR-003, SC-002).
3. **Same moves, same frames.** `finish.py` moves each group part with the group's `INSETS` or `INSETS_IN_A_LIST` transform and applies the Minamitorishima clip (`INSET_DROP_EAST_OF`) to the Ogasawara part, exactly as it does for the municipalities. Frames are not recomputed: the prefecture variant reuses the `_inset_frames` overlay of the matching municipality file, so view boxes are equal by construction (SC-001).
4. **Files.** `data/municipalities/prefectures.json` (all 47, in place; island-group parts as separate regions `13:伊豆諸島` etc.), `prefectures_inset.json` (the moved parts for 13, 46, 47 alone), `prefectures_inset_list.json` (Tokyo's moved parts for a list). The loader joins parts into one region per code; the part IDs never reach the user.
5. **Loader rules.** `source="n03"` follows `municipalities()` exactly: one code with `"inset"` uses that prefecture's single-inset parts and frames; a list moves only Tokyo's groups; `"omit"` drops the group parts; `"in_place"` keeps them. The view box equals `municipalities()`'s for the same arguments: one prefecture takes it (and its frames) from its municipality file; a list computes it from the parts, whose box is their municipalities' box, plus Tokyo's list frames, so a list reads no municipality file. A test compares them for all 47, all three values and several lists. Names: `"ja"` from N03, `"en"` from the Natural Earth map's names (same codes). Metadata: the municipality maps' credit, edition, accuracy note and license.
6. **Natural Earth stays the default.** `prefectures()` and `prefectures(source="natural_earth")` return `load_sample("japan")` as today. With that source, `pref` or `distant_islands` raises `ValueError` naming `source="n03"`.

## Files

| File | Change |
|---|---|
| `scripts/municipalities/build.sh` | `interval=200`; group mapping, prefecture dissolve, `prefs` output |
| `scripts/municipalities/finish.py` | `--groups-json`; prefecture parts, moves, validation, the three files |
| `jp/src/shinymapjp/data/municipalities/*` | regenerated at 200 m; three new files; NOTICE |
| `jp/src/shinymapjp/_prefectures.py` | `pref`, `source`, `distant_islands`; N03 branch |
| `jp/tests/test_prefectures.py`, `test_municipality_data.py`, `test_municipalities.py` | tests below; numbers tied to 100 m updated |
| `jp/README.md` | `source="n03"` and its credit |
| `docs/vignettes/japan.qmd`, `docs/_figures.py` | Kyushu by prefecture cropped like the municipality map; prefecture borders over Kinki's municipalities |
| `docs/objects.json`, `CHANGELOG.md` | API entry regenerated; Unreleased: Added, Changed (200 m) |
| `specs/010-municipalities/plan.md` | decision 1 amended (200 m, this spec) |
| `dev/SPEC.md` | shinymapjp line: N03 prefecture outlines |

## Tests

Unit (`-m unit`):

- For all 47 codes and the three `distant_islands` values, `prefectures(code, source="n03")` has one region with that code and the same view box as `municipalities(code, ...)` (SC-001). The same for Kinki, Kyushu+Okinawa, Kanto and all 47 as lists.
- Every vertex of a prefecture's border appears among its municipalities' vertices, for a sample of prefectures including one with insets (SC-002).
- No `:` part IDs leak; `"omit"` removes Izu and Ogasawara from region 13 but keeps 13; the frames equal the municipality file's frames.
- Metadata carries the credit and `"en"`/`"ja"` names; `prefectures()` unchanged; NE source with `pref`/`distant_islands` raises.
- The data folder stays under 8 MB; `finish.py` validation passes on the committed files.

## Delivery (one PR per task into `feature/012-n03-prefectures`)

1. **T001**: 200 m rebuild of the existing data; tests and doctests updated; spec 010 and NOTICE amended; docs pictures regenerated. Pictures: Osaka, Tokyo inset, Kinki.
2. **T002**: prefecture parts in the build and the three files, with validation tests.
3. **T003**: `prefectures(source="n03")`, tests, README.
4. **T004**: docs section, pictures, API reference, CHANGELOG, dev/SPEC.md.

## Verification

`make lint-python && make format-python && make test`; `make municipalities` twice gives the same files; `make docs`. PR pictures on pr-assets.
