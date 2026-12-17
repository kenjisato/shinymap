# Map Legend Implementation Plan

**Goal:** `legend=Legend(...)` on `input_map`, `output_map`, `Map` and `Wash.build` draws a key beside the map: squares drawn as the map draws them, and text labels. `Legend()` shows what the map is colored with: the scale of the `scale_*` colors given to `fill_color=`, otherwise the map's own Count/Cycle mode.

**Architecture:** Python only. The legend becomes ordinary regions (a `Rect` per square, a `Text` per label) in the `annotation` layer, placed in an area added to the right of or below the map's viewBox, with one aes entry per legend region. The JS components and `StillLife` already draw annotation regions, look each region up by its own ID in the aes payload, and ignore pointer events there, so no JS change is needed (see [research.md](research.md)).

**Status:** Draft 2026-12-15; revised 2026-12-16 (`Legend` takes no colors, #124).

**Spec:** [spec.md](spec.md). API: [contracts/api.md](contracts/api.md).

Paths: `py/` = `packages/shinymap/python/src/shinymap/`.

## Constitution Check

- I (input-first): the legend is not clickable and does not change any input value (FR-009). Pass.
- II (geometry-agnostic): nothing assumes places; the layout uses only the viewBox. Pass.
- III (late serialization): the legend stays typed (`Legend`, `Outline` regions, aes objects) until the payload is built. Pass.
- IV (no shims): `scale_*` keep their signatures; their result is still a `dict`. Pass.
- V (minimal diffs): one new module, one new public class, one new parameter on four entry points. Pass.
- VI (dependencies): none added. Pass.
- VII (docs): aesthetics page section, the population gallery app, the Japan page's population example, API reference. Pass.

## Design decisions

1. **One public name, `Legend`, with no source argument.** `Legend(*, title=None, labels=None, no_data=True, side="right")`, passed as `legend=`. It shows what the map is colored with: the scale in `fill_color=` if any, else the mode's looks. The author never names the colors twice, so the legend cannot show other colors than the map's.
2. **The scale's result carries the scale.** `scale_sequential`, `scale_continuous`, `scale_diverging` and `scale_qualitative` return a `dict` subclass that also stores what made the colors (palette, range or midpoint, category-to-color mapping, neutral color, and whether any region got it). Every use of the result as a dict is unchanged. `MapBuilder.with_fill_color()` keeps the stored scale (`MapBuilder._scale`), and the legend reads it, so the author never types the range or palette twice (FR-004, FR-005). When the map draws a legend, two different scales layered through `fill_color=` raise `ValueError` (the legend cannot tell which to show); without a legend they draw as before. A legend on a map with neither a scale nor a mode with looks raises `ValueError` saying to color the map with a `scale_*` function or give the mode an `aes.Indexed`.
3. **Regions in the annotation layer.** Legend region IDs start with `_legend` (`_legend_box_0`, `_legend_label_0`, `_legend_title`), with one more `_` in front while an outline ID starts with the prefix (`__legend…`, …), so they never meet the author's IDs and never raise. They are added to the outline the map is built from, assigned to `annotation`, and each gets an explicit aes entry (`aes.Shape` for squares, `aes.Text` for text). The legend never appears in `input.<id>()`, tooltips or `main_regions()`.
4. **Looks.** Color-scale squares: the scale's color as fill, the map's base stroke (from the resolved wash), so a square looks like a region of that color. Mode squares (Count, Cycle, Multiple, Single): the resolved look of a region with that value, taken from `StillLife(...).aes(...)` on a one-region sample as `_swatches.py` does (#143), including the select look layered on top for modes that use it. So legend and map come from the same lookup (FR-003, SC-002).
5. **Entries.** Continuous and sequential: 7 squares sampled evenly along the palette, stacked from high (top) to low; labels at tick values placed by position along the strip. Default ticks: both ends and the "nice" values between (1, 2, 2.5 or 5 × 10^k, at most 5 in all), formatted with `:g`; `labels={value: text}` replaces them. Diverging: the same strip from low through mid to high, the midpoint always labeled. Qualitative: one square per category in the scale's color order (sorted, as `scale_qualitative` assigns colors). Mode: one square per value from `mode._values`, the same function swatches use (0, 1, …, "≥ k"); `labels=[...]` renames them in order. `no_data=True` adds a "no data" square in the neutral color when some region got it.
6. **Size and place.** One unit `u = max(width, height) / 25` of the map's viewBox (the `view_box` the author gives, if any). Square `u`, gap `u / 4`, font `0.7 u`, title font `0.8 u`. Label widths are estimated (0.6 × font per Latin character, 1.0 × font per CJK character) since Python has no font metrics; the added area is that wide plus a margin, so labels are not cut (spec edge case). `side="right"` grows the viewBox to the right and centers the legend vertically; `side="bottom"` grows it downward and lays entries in a row.
7. **Where it is attached.** `MapBuilder.with_legend()` stores the `Legend`; the payload step lays it out after the outline and view box are known (also when `Map()` has no outline and takes it from `output_map`). The legend is laid out from each draw's own scale, so `output_map(..., legend=Legend(...))` written once follows every redraw (FR-008); a `Map(legend=...)` from `render_map` replaces it, as `aes` does. `Wash.build(..., legend=)` makes it reach `StillLife` (FR-001).

## Files

| File | Change |
|---|---|
| `py/_legend.py` | new: `Legend`, layout into regions and aes entries |
| `py/aes/color/scale.py` | the four `scale_*` return the dict subclass with the stored scale |
| `py/_map.py` | `Map(legend=)`, `MapBuilder.with_legend()`, layout in the payload step |
| `py/uicore/_wash.py` | `legend=` on `input_map`, `output_map`, `build`; static `output_map` legend merged as `aes` is |
| `py/_swatches.py`, `py/mode.py`, `py/aes/_core.py` | the values a mode can take move to `mode._values`, shared by swatches and the legend; swatches' Count columns change to the legend's values (decision on #233) |
| `py/__init__.py` | export `Legend` |
| `packages/shinymap/python/tests/test_legend.py` | new: tests below |
| `packages/shinymap/python/tests/test_renderer_parity.py` | a legend case |
| `docs/vignettes/aesthetics.qmd` | "Legends" section: the three cases, runnable, with pictures |
| gallery `prefecture-population/app.py` | the population app gets a legend (SC-001) |
| `docs/vignettes/japan.qmd` | the tile-grid population example gets a legend |
| `docs/_figures.py`, `docs/_quarto.yml`, `docs/objects.json` | pictures, API entry |
| `dev/SPEC.md` | Color Scaling Utilities: results carry the scale; new "Legend" subsection |
| `CHANGELOG.md` | Unreleased: Added |

## Tests

Unit (`-m unit`):

- For each scale and for Count, Cycle and Multiple modes, each legend square's resolved look (`StillLife.aes`) equals the look of a map region with that color or value (SC-002).
- Legend boxes lie wholly outside the map's original viewBox and inside the new one, on the Japan sample map (with Okinawa's frame) and on a shinymapjp municipality map (SC-003). The proportions (square size / viewBox size) are equal on both.
- Default ticks for some ranges (0–100, 5.9–7.2, −3–3); `labels=` replaces them; a "no data" square appears only when a region got the neutral color and `no_data=True`.
- Cycle with `labels=["never", "want to", "been"]`; Count with unlimited counts ends with "≥ n".
- `side="bottom"` grows the height, not the width.
- A legend on a map colored by a plain dict, on a `Display` map without an Indexed look, and a legend on a map with two different scales in `fill_color=` raise `ValueError`; two scales without a legend draw as before. An outline with `_legend_x` and `__legend_y` regions gets `___legend…` legend regions and keeps its own; without a legend it draws as before.
- Legend regions are absent from the input value, `main_regions()` and tooltips; maps without `legend=` produce the same payload as before (SC-004).
- An `output_map` legend follows each redraw's scale; a `Map(legend=...)` in `render_map` replaces it.

Integration: the renderer-parity test gets a legend case (JS and `StillLife` draw the same squares and text).

## Delivery (one PR per task into `feature/011-legend`)

1. **T001**: `Legend` for color scales: scale results, layout, `Map`/`output_map`/`build`, tests.
2. **T002**: `Legend` for modes on `input_map`: Count, Cycle, Single/Multiple, tests, parity case.
3. **T003**: docs, gallery app, Japan page example, dev/SPEC.md, CHANGELOG.

## Verification

`make lint && make format && make test`; `make docs` renders the section and the API entry. The PRs show pictures on the pr-assets branch: the population map with its legend (right and bottom), a category map, a Count input, and a municipality map with the same call.
