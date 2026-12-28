# Feature Specification: True-shape prefecture map in shinymapjp

**Feature Branch**: `feature/009-prefecture-outline`

**Created**: 2026-12-11

**Status**: Approved 2026-12-11 (function name `prefectures()`)

**Input**: Carved out of #76. shinymapjp gets one function per prefecture-map style (user's decision, 2026-12-11: one function per style, not one function with a style argument). This feature adds the true-shape prefecture map: the same map as shinymap's bundled `japan` sample (Natural Earth 1:10m, public domain, JIS X 0401 IDs `"01"`–`"47"`, en/ja names), offered as a shinymapjp function next to `tile_grid()`, reusing shinymap's data rather than copying it. No N03 data (that waits for #179).

## Context

shinymapjp is meant to hold Japan's prefecture maps in several styles (#76). Spec 007 adds the first, `tile_grid()`. The true-shape map already exists as shinymap's `load_sample("japan")`, but a user of shinymapjp has to know it lives in another package under another name. Offering it from shinymapjp puts every Japan map in one place, each style as its own function.

Later styles (a simplified, illustrative map; a detailed map from N03 once GSI answers #179) get their own functions or options then; they are out of scope here.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Load the true-shape map from shinymapjp (Priority: P1)

A teacher who uses shinymapjp for the tile grid wants the true-shape map for another slide, and finds it in the same package.

**Why this priority**: It is the whole feature.

**Independent Test**: Load the map from shinymapjp in one call and render it in an `output_map`; compare it with `load_sample("japan")`.

**Acceptance Scenarios**:

1. **Given** shinymapjp is installed, **When** the user calls the new function, **Then** they get an Outline usable directly in `input_map` and `output_map`, with no download.
2. **Given** that Outline and `load_sample("japan")`, **When** they are compared, **Then** they have the same regions, shapes, names, Okinawa inset frame and metadata.
3. **Given** an app on the tile grid, **When** the user swaps `tile_grid()` for the new function, **Then** the app works with the same data and code.

### User Story 2 - Find it in the docs (Priority: P2)

**Independent Test**: The shinymapjp docs page and API reference list the function next to `tile_grid()`.

**Acceptance Scenarios**:

1. **Given** the shinymapjp docs page, **When** the user reads it, **Then** it shows both maps, says how to switch between them, and gives each map's source and license.

### Edge Cases

- shinymap changes its `japan` sample later (for example a newer Natural Earth release): the shinymapjp function follows, since it is the same map.
- Labels: the true-shape map has none, as in the sample; Tokyo or Kagawa are too small for text. Users who need labels use the tile grid.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: shinymapjp MUST provide a function that returns the true-shape map of Japan's 47 prefectures as a shinymap Outline, with no network access.
- **FR-002**: The map MUST be the same as shinymap's `load_sample("japan")`: same region IDs (JIS X 0401 `"01"`–`"47"`), shapes, `_inset_frames` overlay, names (`metadata["names"]["en"]`, `["ja"]`) and source metadata.
- **FR-003**: shinymapjp MUST NOT hold its own copy of the map data; the data stays in one place.
- **FR-004**: Each call MUST return a new Outline, so changing one does not change another.
- **FR-005**: The function is named `prefectures()` and takes no arguments in this feature. A later detailed version (N03, #179) can be an option of the same function; municipalities get their own function.
- **FR-006**: The shinymapjp docs page MUST show the map and how to switch between it and `tile_grid()`, and state its source (Natural Earth 1:10m) and license (public domain); the API reference MUST list the function (constitution VII).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Switching an app between the tile grid and the true-shape map changes one line.
- **SC-002**: A test shows the shinymapjp map equals `load_sample("japan")` in regions, names and metadata.

## Assumptions

- Natural Earth is public domain, so offering the map from shinymapjp needs no new notice beyond what shinymap already gives.
- The R package (#176) may mirror the function later; nothing here depends on it.
- This feature builds on spec 007 (the shinymapjp package and its docs page), merged to dev on 2026-12-11.
