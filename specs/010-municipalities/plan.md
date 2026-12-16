# Municipality Maps Implementation Plan

**Goal:** `shinymapjp.municipalities(pref, *, distant_islands="inset", wards="all")` returns the municipalities of one prefecture, or of a list of prefectures, from N03 2026 as a shinymap Outline, with the credit, accuracy note and license that #179 requires.

**Architecture:** A maintainer script builds the data once from the N03 download, like `scripts/sample_maps/` does for the sample maps: all of Japan in one projection and one simplification, split into one file per prefecture. The package ships those outline JSON files and a loader that joins the files asked for. Nothing is downloaded at run time. shinymap itself is not changed.

**Status:** Approved 2026-12-14. Amended 2026-12-15: whole cities (decision 11, FR-013); insets in a list (decisions 4 and 5, FR-011).

**Spec:** [spec.md](spec.md). Measurements: [research.md](research.md). API: [contracts/api.md](contracts/api.md).

Paths: `jp/` = `packages/shinymapjp/python/`.

## Constitution Check

- II (geometry-agnostic core): Japan data and its loader live in shinymapjp. Pass.
- V (minimal diffs): a build script, data files, one module, docs. Pass.
- VI (dependencies): none added. mapshaper 0.8.13 runs through `npx`, as the sample-map script already does (spec 003). Pass.
- VII (docs grow with the code): docs page section, quartodoc entry, README. Pass.

## Design decisions

1. **Build once, ship JSON.** `scripts/municipalities/build.sh` downloads the 47 N03 2026 zips into a git-ignored cache (`scripts/municipalities/.cache/`), checks each zip's SHA-256 against a list committed in the script, and runs mapshaper once over all of them. Steps: merge the 47 layers; drop codes ending in `000` (所属未定地); dissolve by `N03_007`; project to one Lambert conformal conic for Japan (`+proj=lcc +lat_1=33 +lat_2=43 +lat_0=37 +lon_0=137`); `-simplify interval=100 keep-shapes -clean` (200 m since spec 012, 2026-12-15: the user found 100 m finer than coloring needs, and the room goes to prefecture outlines); write SVG with `svg-scale=1000` (1 unit = 1 km) and 2 decimals. `finish.py` splits it by prefecture into outlines with names and metadata, builds the inset variants, validates, and writes `jp/src/shinymapjp/data/municipalities/<PP>.json` and `<PP>_inset.json` (FR-009). The output keeps only screen coordinates; no GeoJSON or lat/long leaves the cache (FR-004).
2. **One coordinate system (FR-012).** Because every file comes from the same run, any set of prefectures joins along shared borders, and `municipalities("27").viewbox()` is the view that zooms the Kinki map to Osaka. Simplifying all of Japan together keeps the shared borders identical on both sides.
3. **Simplify to 100 m** (research; 200 m since spec 012, see decision 1): as detailed as the earlier 800-wide-per-prefecture setting for small prefectures such as Osaka, finer for large ones, and small enough in total.
4. **Island groups**, fixed in `finish.py`. Each group is moved and framed together.
   - Tokyo: 伊豆諸島 `13361 13362 13363 13364 13381 13382 13401 13402`; 小笠原 `13421`. In the inset map, Minamitorishima (part of 小笠原村) is clipped, as the sample map clips them, so the Ogasawara frame stays small. The in-place map keeps them.
   - Kagoshima: 奄美群島 `46222 46523 46524 46525 46527 46529 46530 46531 46532 46533 46534 46535`. 十島村 stays in place.
   - Okinawa: 先島 `47207 47214 47375 47381 47382`; 大東 `47357 47358`.
   - Shift (and, where needed, scale) values are chosen by looking at the renders, and checked by the frame-overlap rule (the sample maps' rule: a padded bounding-box rectangle per group as the `_inset_frames` overlay; the build fails if a frame overlaps another region's box).
   - Files: `<PP>.json` is true positions for every prefecture. `<PP>_inset.json` exists for 13, 46 and 47 only. `omit` needs no file: the loader drops the group codes.
   - In a list (amended 2026-12-15), only Tokyo's groups move; 46 and 47 stay in place. Tokyo's alone-placement lies over Chiba, so `13_inset_list.json` places the same groups at the same scales south of the Boso Peninsula, and `finish.py` checks its frames against every region of Japan.
5. **Several prefectures.** The loader joins the regions and names of the requested files; the viewBox comes from the joined coordinates (`Outline.viewbox()`), so `omit` also fits the mainland. With `distant_islands="inset"` it loads `13_inset_list.json` for Tokyo and the true-position files for the rest (FR-011).
6. **Names** are `N03_004` + `N03_005` (`大阪市中央区`). Hokkaido's two 泊村 keep the same name; codes are the IDs. No English names.
7. **Index for tests.** The build also writes `data/municipalities/index.csv` (code, prefecture, name) straight from N03's attributes, independent of the geometry. The tests compare each map's region IDs against it (SC-001).
8. **Credit and license (FR-005–FR-007).**
   - `data/municipalities/NOTICE.md`: the credit line, the processing done, the accuracy note, the island handling, and the CC BY 4.0 license of the data. It is also listed in `license-files`, so it is in the wheel's `licenses/` folder too.
   - `jp/LICENSES/CC-BY-4.0.txt`: the license text, in `license-files`.
   - `pyproject.toml`: `license = "MIT AND CC-BY-4.0"`.
   - Each JSON carries the credit in `metadata["credit"]` (contract).
9. **Loader.** `municipalities()` validates `pref`, reads the files with `importlib.resources`, and builds a new `Outline` on each call (FR-008).
10. **Size (SC-004).** About 6.8 MB of JSON at 100 m (Japan, the wholes files and the four inset files), about 2.0 MB compressed in the wheel; 3.95 MB at 200 m (spec 012), 4.8 MB with spec 012's prefecture files. A test keeps the data folder under 8 MB.
11. **Whole cities (FR-013).** The same mapshaper run, after simplify, dissolves a copy of the wards by parent: each designated city's wards by city, Tokyo's 23 special wards into one. Dissolving the simplified shapes keeps each whole's border identical to its neighbors'. `finish.py` maps each parent to its code and e-Stat name with a committed 21-row table (the 20 designated cities and 13100; codes such as 27140 堺市 do not follow a pattern), fails if a parent is missing from the table or a table row finds no wards, and writes `<PP>_wholes.json` for the 16 prefectures that have one (the parent regions only) and `metadata["wards"]` (`{parent code: [ward codes]}`) into each file. The loader drops the merged ward codes and adds the parents for `"special"` (designated cities) and `"none"` (also 13100). 13100 lies on the mainland, so insets are unaffected.

## Files

| File | Change |
|---|---|
| `scripts/municipalities/build.sh`, `finish.py` | new: maintainer build; whole cities (decision 11) |
| `Makefile` | `make municipalities` (maintainer only, needs network and npx) |
| `.gitignore` | `scripts/municipalities/.cache/` |
| `jp/src/shinymapjp/data/municipalities/*.json`, `index.csv`, `NOTICE.md` | new: generated data |
| `jp/LICENSES/CC-BY-4.0.txt` | new |
| `jp/pyproject.toml` | license expression, license-files |
| `jp/src/shinymapjp/_municipalities.py`, `__init__.py` | new function, export |
| `jp/tests/test_municipalities.py` | new: tests below |
| `jp/README.md` | the function, the credit, the license note |
| `docs/vignettes/japan.qmd` | "Municipalities" section: runnable example, Osaka picture, Kyushu cropped from several prefectures, the prefecture-to-municipality drill-down app, the designated-city table, Tokyo's inset picture, credit, accuracy note |
| `docs/_figures.py` | pictures for that section |
| `docs/_quarto.yml`, `docs/objects.json` | API reference entry |
| `CHANGELOG.md` | Unreleased: Added |

## Tests

Unit (`-m unit`):

- For all 47 prefectures, the map's region IDs equal `index.csv`'s codes for that prefecture; IDs are 5 digits starting with the prefecture code (SC-001).
- A list joins: `municipalities(["25", …, "30"])` has the union of the six prefectures' IDs, 245 in all, and its viewBox contains each prefecture's own.
- For 13, 46, 47: `in_place` has no overlay; `omit` lacks exactly the island-group codes; `inset` has the `_inset_frames` overlay and the same IDs as `in_place`. A list with 13 and `"inset"` has Tokyo's groups moved, one frame per group, and frames clear of every other region's box; with 46 or 47 and not 13, it equals `"in_place"`.
- For the other prefectures, every `distant_islands` value returns the same map.
- Metadata has every contract key; `credit` contains `R 7JHf 351` and `2026年1月1日時点`.
- Bad `pref` (`"48"`, `"1"`, `27`, `[]`, `["27", "27"]`) raises `ValueError`.
- Two calls return different objects.
- `wards`: `"special"` on 27 has 27100 and 27140, none of their 31 wards, and 43 regions; `"none"` on 13 has 13100 and no 13101–13123; each whole's bounds equal the union of its wards'; a whole shares border vertices with a neighbor outside the city; `metadata["wards"]` lists the 21 parents across Japan; e-Stat names (`大阪市`, `特別区部`). A bad value raises `ValueError`.
- The data folder stays under 8 MB.
- `finish.py`'s validation runs on the committed JSON (as the sample-map tests do), so the frame rule holds without the network.

## Delivery (one PR per task into `feature/010-municipalities`)

1. **T001**: build script, data, NOTICE, license files, `index.csv`, validation test. A large data PR; the review looks at the pictures and the script, not the JSON.
2. **T002**: `municipalities()`, its tests, README.
3. **T003**: whole cities: build, `<PP>_wholes.json`, `wards=`, tests.
4. **T004**: insets in a list: `13_inset_list.json`, the loader, tests.
5. **T005**: docs page section, pictures, API reference, CHANGELOG.

The 0.5.0 decision (2026-12-20) is the user's, after T002.

## Verification

`make lint-python && make format-python && make test`; `make municipalities` twice gives the same files; `make docs` renders the page and the API entry. The PR shows the pictures (Osaka; Hokkaido; the six Kinki prefectures together; Tokyo in all three placements; Kagoshima and Okinawa insets) on the pr-assets branch.
