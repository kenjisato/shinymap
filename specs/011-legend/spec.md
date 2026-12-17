# Feature Specification: Map legend

**Feature Branch**: `feature/011-legend`

**Created**: 2026-12-15

**Status**: Approved 2026-12-15 (API in contracts/api.md); amended 2026-12-16 (`Legend` takes no colors argument)

**Input**: A slice of #124 for 0.5.0. A legend drawn outside the map: the map's drawing area grows and the legend sits beside the map, so it never collides with insets such as Okinawa's frame (user's decision, 2026-12-15). Squares drawn as the map draws its regions, and text labels, as many as needed. Three cases: Count/Cycle inputs, colors by category, colors by value. The legend comes from the same information as the map's coloring, so the two cannot disagree. Out of scope: fill patterns (#139), clicking legend entries.

## Context

A map that uses color for a value needs a key. Today an app author draws it by hand (#101: an assistant building a choropleth did), and an input whose look changes with each click (Count, Cycle) has no key at all: the app user learns what a color means by clicking. shinymap already holds everything a key needs: the look for each count, the categories and their colors, the range and palette of a value scale. A legend is a row or column of squares and short labels drawn from that information.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Key for a map colored by value (Priority: P1)

A teacher shows prefectures colored by population. Viewers need to know which shade means many people and which means few.

**Why this priority**: It is the case that made people draw legends by hand (#101), and the most common use of color on a map.

**Independent Test**: Color the Japan sample map by population with a value scale, add the legend, render the app; the legend shows the palette from low to high with the low and high values written next to it.

**Acceptance Scenarios**:

1. **Given** a map colored by a value scale, **When** the author asks for a legend from the same scale, **Then** a strip of colored squares from the lowest to the highest color appears beside the map, with value labels at its ends and at a few points between.
2. **Given** colors computed from transformed values (for example the log of population), **When** the author gives the labels to show (for example "1M", "10M"), **Then** the legend shows those labels at the matching positions.
3. **Given** regions without a value (shown in the neutral color), **When** the legend is drawn, **Then** it has a separate "no data" square, unless the author turns it off.
4. **Given** the app changes the coloring (for example the data for another year), **When** the map is redrawn, **Then** the legend matches the new coloring.

### User Story 2 - Key for a map colored by category (Priority: P2)

A student colors municipalities by the party of their mayor, or prefectures by region.

**Independent Test**: Color a map with categories, add the legend; one square and one name per category appear beside the map.

**Acceptance Scenarios**:

1. **Given** a map colored by category, **When** the author asks for a legend from the same categories, **Then** each category has one square in its color and its name, in the order the colors were assigned.

### User Story 3 - Key for a Count or Cycle input (Priority: P2)

A survey map asks students to click prefectures they have visited once, twice, three or more times (Count), or to mark each as "never / want to / been" (Cycle).

**Independent Test**: Build a Count input with a custom look per count, add the legend; one square per value the input can take appears, drawn exactly as a region in that state.

**Acceptance Scenarios**:

1. **Given** a Count or Cycle input, **When** the author asks for a legend, **Then** it shows one square per value the input can take (0, 1, 2, …, and "≥ k" for the last, where every higher count looks the same), each drawn as a region with that value is drawn.
2. **Given** a Cycle input, **When** the author gives a name for each state (for example "never", "want to", "been"), **Then** the legend shows those names instead of the numbers.

### Edge Cases

- **Small screens**: the map and its legend shrink together; the legend's text stays in proportion to the map.
- **Very different map sizes**: the text and squares are sized relative to the map, so a legend looks the same on a prefecture map and on a municipality map whose coordinates are a thousand times larger.
- **Long labels**: the drawing area grows to fit them; labels are not cut off.
- **Many categories** (say 20): the legend wraps or grows; drawing stays correct, readability is the author's choice.
- **Insets and frames**: the legend is outside the map's area, so it never overlaps a region, an inset or a frame.
- **Clicks**: the legend is not clickable and does not change the input's value.
- **Maps without a legend**: nothing changes; existing apps draw exactly as before.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: An author MUST be able to add a legend to a map shown in an app, and to a static figure drawn by `StillLife`.
- **FR-002**: The legend MUST be drawn outside the map's own area, by growing the drawing area on one side, so it never overlaps the map's regions, insets or frames. The author chooses the side: right (default) or bottom.
- **FR-003**: Its squares MUST be drawn the way the map draws a region in that state or color, so the key matches the map.
- **FR-004**: A value-scale legend (sequential, continuous or diverging) MUST come from the same range and palette that colored the map; the author does not enter them twice. It shows the color strip, value labels (by default the range's ends and a few round values between; or labels the author gives), and a "no data" square when regions lack a value.
- **FR-005**: A category legend MUST come from the same category-to-color mapping that colored the map, one entry per category, in the order the colors were assigned.
- **FR-006**: A Count or Cycle legend MUST come from the input's own mode and look: one entry per value the input can take, labeled with the value or with names the author gives.
- **FR-007**: Text and squares MUST be sized relative to the map's size, so the same call gives a legend of the same proportion on any map.
- **FR-008**: When the app redraws the map with new colors, the legend MUST change with them.
- **FR-009**: The legend MUST NOT be clickable or change any input value.
- **FR-010**: The labels MUST be text, so the key does not rely on color alone and screen readers can read it.
- **FR-011**: The docs MUST show each of the three cases with a runnable example and picture, and the API reference MUST list the new API (constitution VII).

### Key Entities

- **Legend**: an ordered list of entries (a look and a label), with a kind (value strip, categories, or input values), a side, and optional title.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The gallery's population app gets a legend by adding one call and no color or range values typed a second time.
- **SC-002**: For each case, a test checks that every legend square has the same look as the map draws for that value or category.
- **SC-003**: A legend on the Japan sample map with Okinawa's frame, and on a municipality map, overlaps no region or frame (checked by the boxes of the drawn elements).
- **SC-004**: Apps that do not ask for a legend render exactly as before (existing tests pass unchanged).

## Assumptions

- "Outside the map" means inside the same drawing, in an area added beside the map, so the map and legend scale together; a separate page element is not needed.
- The legend is part of the drawing, made of the same kinds of elements as any other annotation (squares and text), not a separate thing only the app knows. So the move-and-scale tool planned in #220 (0.6.0) can later move it, for example into an empty stretch of sea; this feature only places it outside.
- Title: optional, one line above the entries.
- Number format of default value labels: plain, with round values; authors who need units or other formats give the labels.
- Fill patterns (#139) and legends for several looks at once (by group) are out of scope; a later spec can add them.
- The R package is planned but not in scope.
- The swatch drawing from #143 (one sample per state) is a starting point for drawing squares as the map does.
