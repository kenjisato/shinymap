# Feature Specification: Municipality maps in shinymapjp

**Feature Branch**: `feature/010-municipalities`

**Created**: 2026-12-12

**Status**: Approved 2026-12-13 (island placement: all three, FR-011); amended 2026-12-14 (several prefectures in one map, US2, FR-012); amended 2026-12-15 (whole cities, FR-013; insets in a list, FR-011)

**Input**: Carved out of #76. Municipality maps for shinymapjp from 国土数値情報 行政区域 N03, 2026 edition (2026-01-01, approval R 7JHf 351, CC BY 4.0). Unblocked by #179's decision: no GSI inquiry; conditions are a credit with processing wording plus the N03 approval number, a note that the maps are not for surveying or positional accuracy, and the 2026 edition. One function per map style (009 FR-005: municipalities get their own function). Region IDs are 5-digit 地方公共団体コード (N03_007), wards for designated cities. Simplified, projected screen coordinates (no lat/long), SVG paths in shinymap's outline JSON. Target scale is at most a few hundred clickable regions per map.

## Context

shinymapjp has two prefecture maps (`tile_grid()`, `prefectures()`). Teachers and researchers in Japan also work with municipal data (population, elections, school districts) and need a map where each 市区町村 is a region they can click or color. #179 settled the terms for using N03; this feature ships the first maps built from it.

A map covers one prefecture or a few neighboring ones. The first app that needs it is a student's regional app: all 245 municipalities of the six Kinki prefectures in one map, and a prefecture map that opens into one prefecture's municipalities on click. All of Japan at once is about 1,900 regions, well beyond the few hundred a shinymap map is designed for, and too small to click.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Color one prefecture's municipalities by value (Priority: P1)

A teacher in Osaka has a table of municipal population change keyed by 地方公共団体コード and wants a colored map of Osaka for a class app.

**Why this priority**: It is the main use and the smallest useful slice.

**Independent Test**: Load Osaka's map in one call, pass values keyed by code to `output_map`, and see every municipality colored.

**Acceptance Scenarios**:

1. **Given** shinymapjp is installed, **When** the user asks for a prefecture's municipality map by its JIS X 0401 code (`"27"`), **Then** they get an Outline usable directly in `input_map` and `output_map`, with no download.
2. **Given** a table keyed by 5-digit 地方公共団体コード (e.g. `"27128"` for 大阪市中央区), **When** it is passed as values, **Then** each code matches one region; by default designated cities appear as their wards.
3. **Given** the Outline, **When** the user reads its metadata, **Then** they find each region's Japanese name, the N03 edition (2026-01-01) and the source credit.
4. **Given** a table downloaded from e-Stat's municipal data with city totals (e.g. `"27100"` 大阪市, `"13100"` 特別区部), **When** the user asks for the map at the matching level (FR-013), **Then** each code matches one region with no code translation.

### User Story 2 - Several prefectures in one map (Priority: P1)

A student's app compares the municipalities of the six Kinki prefectures (25–30) on one map and zooms to one prefecture on request. A second view starts from `prefectures()` and switches to the clicked prefecture's municipalities.

**Why this priority**: It is the app that asked for this feature (2026-12-14), with a deadline.

**Independent Test**: Ask for the six codes as a list, color all regions, and set the map's view to one prefecture's extent.

**Acceptance Scenarios**:

1. **Given** a list of prefecture codes, **When** the user asks for their municipality map, **Then** they get one Outline with every municipality of those prefectures, and neighboring prefectures meet along their shared borders with no gap or overlap.
2. **Given** the Kinki map, **When** the user sets the view to Osaka's extent (the extent of Osaka's own municipality map), **Then** Osaka fills the view with the same detail as Osaka's own map.
3. **Given** an app showing `prefectures()`, **When** the user clicks a prefecture and the app redraws the map with that prefecture's municipalities, **Then** the clicked code is directly the argument to the municipality function (no translation).

### User Story 3 - Select municipalities as input (Priority: P2)

A student app asks the user to click their home municipality.

**Independent Test**: Use the map in `input_map`, click a municipality, read back its code.

**Acceptance Scenarios**:

1. **Given** Hokkaido's map (the largest, about 190 regions), **When** the user clicks a small town, **Then** the input returns that town's code.

### User Story 4 - Find it, with its source, in the docs (Priority: P2)

**Acceptance Scenarios**:

1. **Given** the shinymapjp docs page, **When** the user reads it, **Then** it shows a municipality map with a runnable example, the credit line with the N03 approval number, and the note that the maps are not for surveying or positional accuracy.

### Edge Cases

- **Unknown code**: asking for `"48"` or `"1"` raises an error naming the valid codes `"01"`–`"47"`. An empty list, or a code given twice, raises an error too.
- **Distant islands**: Tokyo's map includes the Izu and Ogasawara islands, up to about 1,000 km from Shinjuku; Kagoshima includes the Amami islands. At true positions the mainland shrinks to a corner. The user chooses how they are placed (FR-011).
- **Areas with no municipality**: N03 codes 所属未定地 as `PP000` (seven prefectures). They are not regions.
- **Disputed areas**: N03 includes the six Northern Territories villages under Hokkaido with their own codes. The map follows N03 as published.
- **Very small municipalities** (e.g. 舟橋村): stay as their own region even when tiny after simplification.
- **Names**: wards carry the city name (`"大阪市中央区"`, not `"中央区"`); a whole city is `"大阪市"`, Tokyo's 23 wards together `"特別区部"`, as e-Stat names them. One name repeats: Hokkaido has two 泊村 (`01403`, `01696`); codes, not names, are the IDs.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: shinymapjp MUST provide a function `municipalities(pref)`, separate from `prefectures()`, that takes one prefecture's JIS X 0401 code (`"01"`–`"47"`) or a list of them and returns those prefectures' municipality map as a shinymap Outline, with no network access.
- **FR-002**: Region IDs MUST be the 5-digit 地方公共団体コード as in N03 (N03_007); by default a designated city's wards are separate regions and the city itself is not (FR-013).
- **FR-003**: The Outline MUST carry Japanese names (`metadata["names"]["ja"]`) for every region, and metadata naming the source, the edition (2026-01-01), the license (CC BY 4.0) and the credit line.
- **FR-004**: Shapes MUST be simplified and projected to screen coordinates; the data MUST NOT contain latitude/longitude, and MUST NOT be offered as GeoJSON, shapefile or other GIS formats (#179's basis).
- **FR-005**: The credit MUST read, with the edition's URL: 「「国土数値情報（行政区域データ）」（国土交通省）（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html）をもとに shinymapjp 作成（2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）」. It MUST appear in a NOTICE file in the package, in the data's metadata, and on the docs page.
- **FR-006**: The NOTICE and the docs page MUST say that the maps are not for surveying or any use that needs positional accuracy.
- **FR-007**: The package's license MUST state that the N03-derived data is CC BY 4.0 while the code stays MIT.
- **FR-008**: Each call MUST return a new Outline, so changing one does not change another.
- **FR-009**: The data MUST be rebuildable from the stated N03 download by a script in the repository, so a later edition can be added the same way.
- **FR-010**: The docs page MUST show the function in use with a runnable example, the credit and the accuracy note; the API reference MUST list it (constitution VII).
- **FR-011**: For prefectures with distant island groups, the user MUST be able to choose one of three placements (user's decision, 2026-12-12):
  - **inset** (default): each distant group is drawn in a framed inset near the mainland, as Okinawa is in `prefectures()`;
  - **true positions**: everything where it is;
  - **leave out**: municipalities lying wholly in a distant group are not regions; the docs say which ones.
  Which island groups count as distant is a fixed, documented list per prefecture, set in the plan. For prefectures with none, the three choices give the same map. Inset is the default for a map of several prefectures too, but there only Tokyo's groups move, placed south of the Boso Peninsula and clear of every other prefecture, since beside Tokyo they would lie over Chiba. Kagoshima's and Okinawa's groups stay where they are: in a regional map they sit between or beside their neighbors, and a frame among them looks wrong (user's decision, 2026-12-15, replacing the 2026-12-14 error).
- **FR-013**: One choice MUST say which wards are regions, so a map matches a table at e-Stat's levels (user's decision, 2026-12-15):
  - **all wards** (default): designated cities as their wards, Tokyo's 23 special wards each;
  - **special wards only**: each designated city is one region with its city code (`"27100"` 大阪市); Tokyo's special wards stay separate, since each is a municipality;
  - **no wards**: designated cities whole, and Tokyo's 23 special wards one region, `"13100"` 特別区部.
  A whole city has no inner ward lines, and its border matches its neighbors' as the wards' does. The metadata MUST list each city's wards (and 13100's), so ward-level data can be summed to the city. Codes and names follow e-Stat (20 designated cities and 13100, checked 2026-12-15).
- **FR-012**: All maps MUST share one coordinate system, so a map of several prefectures joins them along their true borders, and one prefecture's own map gives the view that zooms a larger map to that prefecture (US2).

### Key Entities

- **Municipality map**: one prefecture or several (FR-012, US2); regions keyed by 地方公共団体コード; Japanese names; source metadata (source, edition, license, credit).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For all 47 prefectures, alone or with their neighbors, with inset or true positions, every N03 地方公共団体コード of that prefecture is exactly one region, and no region has another prefecture's code. With leave out, the same holds except for the documented island municipalities. With special wards only or no wards, the merged wards are replaced by their city's (or 13100's) code.
- **SC-002**: A user colors a prefecture's municipalities from a code-keyed table with one function call and no code translation.
- **SC-003**: The shapes stay recognizable: each municipality is visible and clickable on a map 800 units wide, including in Hokkaido.
- **SC-004**: Installing shinymapjp with all 47 maps stays small enough for a classroom laptop; the plan measures the size and sets the limit.

## Assumptions

- Only the 2026 edition ships; earlier or later editions are out of scope. The edition is stated so users can match their data year.
- English names are out of scope: N03 has none. They can come later from another source.
- No labels, as in `prefectures()`; municipalities are too small for text.
- A map of every municipality in Japan (about 1,900 regions) is beyond shinymap's target scale, so it is not a supported use: passing all 47 codes builds one, but it is not tested and gets no shortcut. Prefecture outlines from N03 were out of scope here; spec 012 (`specs/012-n03-prefectures/`) added them.
- No base map (roads, place names, tiles) under the regions: a shinymap map shows the regions only (user's decision, 2026-12-14).
- Other mixes of wards and whole cities (e.g. Osaka by ward, Sakai whole) are out of scope; `Outline.relabel` can merge regions, inner lines included.
- **Municipal mergers** (later feature): users with older data need to map pre-merger codes onto the 2026 regions, e.g. with Kondo's municipality code converter (RIETI TP 19-T-001, 1980–2020). This feature keeps that possible by using N03's codes unchanged and recording the edition in the metadata; the conversion itself is out of scope (#210).
- Building the data may need a new build tool; it is a development dependency only and needs user approval in the plan (constitution VI).
- The R package (#176) may mirror the function later.
