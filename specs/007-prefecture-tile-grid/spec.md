# Feature Specification: Prefecture tile grid in shinymapjp

**Feature Branch**: `feature/007-prefecture-tile-grid`

**Created**: 2026-12-07

**Status**: Approved 2026-12-08 (square layout A and hexagon layout H on #178; labels Japanese by default)

**Input**: Issue #178 (carved out of #76): shinymapjp prefecture tile grid. 47 prefectures as equal-size cells (square, and hex as a variant), IDs JIS X 0401 `"01"`–`"47"` like shinymap's `japan` sample map, en/ja names, usable directly in `input_map`/`output_map`. Self-drawn, MIT, no survey data.

## Context

shinymap's `japan` sample map draws prefectures at their true shapes. On it Tokyo, Osaka and Kagawa are a few pixels wide and Hokkaido fills a fifth of the map, so a choropleth is dominated by large rural prefectures and small ones are hard to click. A tile grid gives every prefecture one cell of the same size, placed roughly where it lies, with the main islands kept apart as on a map. It is a common way to show prefecture statistics in Japanese media and textbooks.

The grid is drawn by hand from cell positions, with no survey data, so it can ship now under MIT. It is the first real content of `shinymapjp`, which is a placeholder today.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Color prefectures by value on equal cells (Priority: P1)

A teacher or researcher has a value per prefecture (population, a survey result) keyed by prefecture code and shows it on an `output_map` where every prefecture gets the same area.

**Why this priority**: This is why tile grids exist; it is the main use in Japanese teaching and research.

**Independent Test**: Install shinymapjp, load the square grid in one line, and render an `output_map` colored from a 47-entry dict keyed `"01"`–`"47"`.

**Acceptance Scenarios**:

1. **Given** shinymapjp is installed, **When** the user loads the square tile grid, **Then** they get an Outline usable directly in `input_map` and `output_map`, with 47 regions of equal size and no extra download.
2. **Given** data keyed by JIS X 0401 code, **When** the same data and aesthetics are used with shinymap's `japan` sample map and with the tile grid, **Then** both render with no change to the data or the code other than the outline.
3. **Given** the grid, **When** the user looks at it, **Then** each cell shows which prefecture it is, and the arrangement reads as a map of Japan: the five islands of FR-005 stand apart with sea between them, and each region's prefectures sit next to each other.

---

### User Story 2 - Click a small prefecture as easily as a large one (Priority: P2)

A student answers a quiz with `input_map` on the tile grid; Tokyo and Kagawa are as easy to click as Hokkaido.

**Why this priority**: Input is shinymap's first purpose; the grid fixes the tiny-target problem of the true-shape map.

**Independent Test**: In an `input_map` on the grid, clicking each cell returns that prefecture's code.

**Acceptance Scenarios**:

1. **Given** an `input_map` on the grid in any mode, **When** the user clicks a cell, **Then** the input value contains that prefecture's code (`"13"` for Tokyo), exactly as with the `japan` sample map.
2. **Given** an `input_map`, **When** the user clicks a cell's label, **Then** the click selects the cell (labels never block clicks).

---

### User Story 3 - Hexagon variant (Priority: P3)

A user prefers hexagons, where each cell has six neighbors and the rows stagger.

**Why this priority**: A common alternative to squares, cheap once the square grid exists; not needed for the main use.

**Independent Test**: Load the hex grid and repeat the tests of Stories 1 and 2.

**Acceptance Scenarios**:

1. **Given** shinymapjp, **When** the user asks for the hexagon grid, **Then** they get an Outline with the same 47 IDs, names and labels as the square grid, cells drawn as equal regular hexagons.

---

### User Story 4 - Know where it comes from and how it may be used (Priority: P3)

A teacher puts a screenshot of the grid in handouts and wants to know whether credit or a license notice is needed.

**Independent Test**: The docs page and the package state that the grid is self-drawn, contains no survey data, and is MIT.

**Acceptance Scenarios**:

1. **Given** the docs page for the grid, **When** the user reads it, **Then** it says the layout is original to shinymapjp, uses no survey data, and is MIT, and it shows a copyable app.

### Edge Cases

- Okinawa: placed apart from Kyushu (bottom left), as on most tile maps; the gap is sea, not a missing cell.
- Hokkaido: one cell like every other prefecture. With the islands kept apart by sea, the grid still reads as Japan, and the grid stays equal-area for choropleths.
- A user's data has 47 entries plus a national total (`"00"`) or misses some prefectures: unknown IDs and missing prefectures behave as they do on any shinymap outline (no special handling in shinymapjp).
- Labels in Japanese need a font with Japanese glyphs: browsers have one; the docs note that static exports render with whatever font the viewer has.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: shinymapjp MUST provide a square tile grid of Japan's 47 prefectures, loadable in one call as a shinymap Outline, with no network access.
- **FR-002**: shinymapjp MUST provide a hexagon tile grid with the same IDs, names and labels, chosen in the same call.
- **FR-003**: Region IDs MUST be the JIS X 0401 two-digit codes `"01"`–`"47"`, the same set as shinymap's `japan` sample map. Each prefecture is one region.
- **FR-004**: Every prefecture, Hokkaido included, MUST be exactly one cell; all cells in a grid MUST be the same shape and size (squares, or regular hexagons for FR-002), so the grid is equal-area; cells MUST NOT overlap.
- **FR-005**: The layout MUST follow these rules:
  1. **Islands apart.** Prefectures belong to five islands: Hokkaido (`01`), Honshu (`02`–`35`), Shikoku (`36`–`39`), Kyushu (`40`–`46`) and Okinawa (`47`). Cells of different islands MUST NOT touch, not even at a corner: at least one empty cell (sea) lies between them. Okinawa is apart from Kyushu too.
  2. **Islands whole.** Within an island, cells MUST be connected edge to edge.
  3. **Regions together.** The prefectures of each of the eight regions (Hokkaido, Tohoku, Kanto, Chubu, Kinki, Chugoku, Shikoku, Kyushu-Okinawa) MUST be connected edge to edge, Okinawa excepted.
  4. **Islands where they are.** Hokkaido is north-east of Aomori; Shikoku is south of Chugoku and west of Kinki's south end; Kyushu is south-west of Yamaguchi; Okinawa is south-west of Kyushu.
  5. **The approved table.** Cell positions are those of the mockups the user approves on #178: square, mockup A (Hokkaido 1×1) in https://github.com/kenjisato/shinymap/issues/178#issuecomment-7487651222; hexagon, mockup H in https://github.com/kenjisato/shinymap/issues/178#issuecomment-7496489092 (same column and row as A, odd rows shifted half a cell right). In the hexagon grid, "touch" and "connected" mean sharing an edge. Later changes to positions are shown as a picture before they are made.
- **FR-006**: The Outline MUST carry English and Japanese names for each ID, in the same place and form as the `japan` sample map (`metadata["names"]["en"]`, `["ja"]`, full names such as `"東京都"`).
- **FR-007**: Each cell MUST show a label naming its prefecture. Labels MUST NOT receive clicks. By default labels are Japanese short names (`東京`, `北海道`, `大阪`, `神奈川`); the user MUST be able to choose English labels (`Tokyo`) or no labels instead.
- **FR-008**: The grid MUST be self-drawn from cell positions, with no data derived from survey maps, and MUST be distributed under MIT. The package and the docs page MUST say so.
- **FR-009**: A user-facing docs page MUST show the grid in use with a copyable app, and the API reference MUST list the new function (constitution VII).
- **FR-010**: The Outline MUST record its source in metadata (`source`, `license`, `id_scheme`), as the sample maps do.

### Key Entities

- **Tile grid**: an Outline of 47 regions, one per prefecture, keyed by JIS X 0401 code; shape is square or hexagon.
- **Cell position**: a prefecture's column and row in the grid; the layout is the table of 47 positions per shape.
- **Island**: one of the five groups of FR-005, kept apart from the others by sea.
- **Label**: text inside a cell naming the prefecture; part of the outline's annotation, not a region.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user with shinymap and shinymapjp installed can show a prefecture choropleth on the tile grid in at most 5 lines more than a Shiny "hello world".
- **SC-002**: Swapping `load_sample("japan")` for the tile grid in an existing app changes one line and nothing else.
- **SC-003**: All 47 cells have equal area (within rounding), and at the same map width each cell is larger than the median prefecture on the `japan` sample map.
- **SC-004**: Rules 1–3 of FR-005 are checked by a test: no two islands touch (corners included), each island is connected, and each region is connected (Okinawa excepted).

## Assumptions

- The layout is drawn for this package. Published tile maps of Japan are used only as evidence of common conventions (Hokkaido top right, Okinawa apart); no layout is copied.
- Publishing shinymapjp to PyPI is a separate release step on the maintainer's word, not part of this feature. Until then the package is MIT only.
- The JavaScript side of shinymapjp stays a placeholder; the grid is an Outline that shinymap's renderer already draws.
- The R package (#176) may reuse the same layout later; nothing here depends on it.
- N03-derived municipal outlines are out of scope (#76, pending GSI's answer).
