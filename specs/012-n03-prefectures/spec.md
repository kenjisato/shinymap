# Feature Specification: Prefecture outlines that match the municipality maps

**Feature Branch**: `feature/012-n03-prefectures`

**Created**: 2026-12-15

**Status**: Clarified 2026-12-15 (API form: `prefectures(source="n03")`; all N03 data simplified at 200 m to stay within the size limit)

**Input**: #223. Prefecture outlines dissolved from N03 2026 in the same run as the municipality maps (spec 010), so their borders and coordinates match `municipalities()` exactly. `prefectures()` from Natural Earth stays as it is. 0.5.0 if possible (user, 2026-12-15).

## Context

shinymapjp has two kinds of true-shape map that cannot be combined (#223). `prefectures()` is Natural Earth, scaled to width 800, Okinawa in a frame. `municipalities()` is N03, in kilometres on one Lambert projection. So a view box from one does not fit the other, and their borders do not line up when overlaid. A map of Kyushu with only prefecture borders, cropped to the same view as a Kyushu municipality map, cannot be made today.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A regional map with prefecture borders (Priority: P1)

A student shows Kyushu's prefectures colored by a value, cropped to the same view as their Kyushu municipality map, and switches between the two.

**Why this priority**: It is the case #223 was opened for.

**Independent Test**: Ask for Kyushu's prefecture outlines; set the view to the extent of the Kyushu municipality map; both maps show Kyushu in the same place and size.

**Acceptance Scenarios**:

1. **Given** a list of prefecture codes, **When** the user asks for their N03 prefecture outlines, **Then** they get an Outline with one region per prefecture, IDs `"01"`–`"47"`, usable in `input_map` and `output_map`.
2. **Given** the municipality map of the same prefectures, **When** the two are drawn with the same view box, **Then** each prefecture's border lies exactly on the outer border of its municipalities.
3. **Given** a single prefecture code, **When** the user asks for its outline, **Then** its view box equals that of the prefecture's municipality map.

### User Story 2 - Prefecture borders over a municipality map (Priority: P2)

A teacher colors Kinki's municipalities and wants the prefecture borders drawn thicker on top, as maps in textbooks do.

**Independent Test**: Draw the Kinki municipality map, add the matching prefecture outlines as a non-clickable layer with a thick stroke, and see the borders sit on the municipal borders.

**Acceptance Scenarios**:

1. **Given** the municipality map and the prefecture outlines of the same prefectures, **When** the outlines are added as lines over the municipality map, **Then** the lines follow the municipal borders with no visible offset at any zoom.

### User Story 3 - All of Japan by prefecture, from N03 (Priority: P3)

**Independent Test**: Ask for all 47; the map shows Japan in the same coordinates as a municipality map of all 47.

**Acceptance Scenarios**:

1. **Given** no prefecture code (or all 47), **When** the user asks for the outlines, **Then** they get all 47 prefectures, with distant islands placed as `municipalities()` places them for the same list.

### Edge Cases

- **Distant islands**: Tokyo's, Kagoshima's and Okinawa's island groups follow the same `distant_islands` rule as `municipalities()` for the same codes (spec 010 FR-011): moved, in place, or left out, with the same frames. The island parts stay part of their prefecture's region.
- **Invalid codes, empty list, repeated code**: the same errors as `municipalities()`.
- **Credit**: the outlines come from N03, so they carry the same credit and accuracy note as the municipality maps; `prefectures()` (Natural Earth) still needs none.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: shinymapjp MUST provide prefecture outlines built from N03 2026 in the same run, projection and simplification as the municipality maps, for any one prefecture, any list of prefectures, or all 47, with no network access.
- **FR-002**: Region IDs MUST be the JIS X 0401 codes `"01"`–`"47"`, with Japanese names in the metadata, as `prefectures()` and `municipalities()` use.
- **FR-003**: For the same codes and `distant_islands`, the outlines and the municipality map MUST share coordinates: each prefecture's border coincides with the outer border of its municipalities, and the view boxes are equal.
- **FR-004**: `distant_islands` MUST take the same values and follow the same rules as in `municipalities()`.
- **FR-005**: The metadata MUST carry the same credit, edition and accuracy note as the municipality maps (spec 010 FR-005, FR-006).
- **FR-006**: `prefectures()` without the new option MUST stay unchanged (Natural Earth, no credit needed).
- **FR-007**: The outlines are an option of `prefectures()`: `prefectures(source="n03")`, as spec 009 FR-005 foresaw (user's decision, 2026-12-15). The default source stays Natural Earth.
- **FR-009**: The municipality maps MUST be rebuilt at 200 m with every spec 010 requirement still met (IDs, borders shared between prefectures, insets, whole cities).
- **FR-008**: The docs MUST show a runnable example of a regional prefecture map matched to a municipality map, and of prefecture borders over a municipality map, with pictures; the API reference lists the new API (constitution VII).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For each of the 47 prefectures, the outline's view box equals its municipality map's view box.
- **SC-002**: Every vertex of each prefecture's border is a vertex of its municipalities' outer border (checked by a test).
- **SC-003**: The data folder stays under spec 010's 8 MB limit. To make room, all N03 data, municipalities included, is simplified at 200 m instead of 100 m (user's decision, 2026-12-15, after comparing 100, 200 and 300 m on #223: borders at 100 m are finer than coloring needs).

## Assumptions

- The outlines are dissolved from the municipalities after simplification, as the whole cities are (spec 010 decision 11), so borders match exactly.
- Okinotorishima and Minamitorishima follow the municipality maps' handling (Minamitorishima clipped from Tokyo's inset).
- The R package (#176) is out of scope.
