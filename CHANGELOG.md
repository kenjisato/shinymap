# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Shiny Express support** (#177): in an Express app, write `output_map(...)` as a
  `with` block around the `@render_map` that fills it; each session draws with its
  own settings. A `@render_map` on its own also draws (default size and
  `Display()`, outline from `Map(outline)`). New vignette "Shiny Express".
- **`StillLife(result)`** (#177): pass the `@render_map` function itself to draw the
  map its output shows, in Core and in Shiny Express, for example to save it as SVG
  with `render.download_button`. The function runs again for each picture.

## [0.5.1] - 2026-12-27

### Added

- `update_map(id, fill_color=...)` repaints an `input_map` with a color per region, as
  `Map(fill_color=)` does, and the user's selection stays (#155).
- `update_map(id, outline=...)` gives an `input_map` new regions without rebuilding the
  UI. The selection starts over; give `tooltips=` and `aes=` / `fill_color=` for the new
  regions in the same call (#155).
- `Outline.check(aes=, fill_color=, tooltips=, value=, mode=)` raises if those name
  regions the outline does not have, as `input_map()` does at startup. Use it in a test
  to try every outline and look an app switches among with `update_map` (#155).

### Fixed

- `update_map(id, aes=...)` now changes an `input_map`'s look. It used to replace the
  map's whole look with an unresolved one, or fail to send for an `aes.ByGroup` of
  aesthetics. The update is layered over the map's own `input_map(aes=)` and its wash,
  as `Map(aes=)` is over `output_map(aes=)`; each update replaces the previous one's
  look. A map with a legend repaints its legend too. Names the map does not have give
  a warning (#155).

- An `output_map` drawn again by `@render_map` is updated in place: only the regions
  whose look changed repaint. It used to be rebuilt from scratch, so the whole map
  blinked on each redraw, for example on every click of a map that recolors when
  clicked (#245). `update_map` on an output map updates it in place too.
- The `Wash()` docs said `shape=None` (and `aes.ByState(base=None)`) makes shapes
  invisible. It never did: `None` gives the built-in base look with no select or hover
  look, as `Wash()` does, and in `glaze()` it drops that wash's look for the kind. The
  docs now say so. To hide regions, move them to the outline's hidden layer
  (`outline.move_layer("hidden", ...)`) (#260).

### Changed

- `update_map(id, aes=...)` on an `output_map` raises a `ValueError` that points to
  `Map()` from `@render_map`, which owns an output map's look (#155).
- `update_map` sends its update after the session's outputs of the same reactive cycle,
  so it reaches a map that `@render.ui` builds in that cycle. Called before the map
  exists, `outline=`, `aes=` and `fill_color=` give a warning and are ignored (#155).
- `@render_map` must return a `Map`; anything else raises `TypeError`. It used to pass
  a Tag or TagList through unchanged, undocumented. For other UI, use `@render.ui`
  (#245).
- The data scales share one rule for missing values: a region whose value is missing,
  `None` or NaN has no value and gets the "no data" color (#259).
  - `scale_diverging`: regions without a value used to take `mid_color`, so the
    legend's "no data" square matched its midpoint; they now take the same "no data"
    color as the other scales (`NEUTRALS["fill"]`). NaN used to
    count as a value (a NaN region got the high color, or with NaN first every
    region got the mid color); it is now no value.
  - `scale_qualitative` accepts numbers as categories (class codes such as 1, 2, 3)
    and sorts them by value; `Legend()` shows them, and `Legend(labels={1: "..."})`
    names them. Names and numbers mixed raise a `ValueError`. A NaN category is no
    category.
- `Legend()` on a map colored with a plain dict now says why there is nothing to show:
  a dict made from a `scale_*` result (`dict(colors)`, `{**colors}`, `colors | other`,
  `colors.copy()`, a dict comprehension) loses the scale. Pass the `scale_*` result
  itself, and drop regions from the data before calling `scale_*` (#264).

## [0.5.0] - 2026-12-20

### Added

- `Legend`: a key beside the map, given as `legend=` to `input_map`, `output_map`,
  `Map` or a wash's `build()` (`default_wash.build()`). `Legend()` shows what the map is colored with: for colors
  from a `scale_*` function given to `fill_color=`, a strip of the palette with value
  labels, or one square per category, plus a "no data" square. Given once to
  `output_map`, it follows every `@render_map` redraw. `labels=` sets your own
  labels, `side="bottom"` puts it below the map. On an input map, `Legend()` shows
  one square per value a click can give (Count, Cycle, selected / not selected), and
  `labels=["never", ...]` names them. The drawing grows to make room, so the legend
  never covers the map. The `scale_*` functions still return a dict of colors, which
  now also remembers its scale. A map with a legend whose `fill_color=` layers
  colors from two different `scale_*` calls raises `ValueError`; without a legend
  such a map draws as before (#124).

- `default_wash.glaze(...)` makes a wash that starts from the default look and
  changes only what you pass: hovered and selected regions keep the default look
  unless you set `select=` or `hover=`. Any wash has `WashResult.glaze`, and the wash
  you start from is not changed (#170).

- The docs site publishes `sitemap.xml`. The dev docs (`/dev/`) ask search engines not
  to index them, so search results lead to the release docs.

- `StillLife(Map(...))` and a wash's `build()` (`default_wash.build()`) warn when `value=`, `fill_color=`,
  `tooltips=`, `aes=` or `layers=` name regions the map does not have. The picture is
  still drawn and those names are ignored. To pass only the map's regions:
  `{k: v for k, v in data.items() if k in outline.regions}`. A `Map(...)` returned
  from `@render_map` warns the same way, as `@render_map "id"`, in the app's console
  (#169).

- `shinymapjp` 0.2.0 (requires shinymap 0.5.0 or later) adds two maps.
  `shinymapjp.municipalities()`: Japan's municipalities (市区町村) of one prefecture or
  several as one map, keyed by 5-digit 地方公共団体コード, from 国土数値情報 N03 2026
  (CC BY 4.0; show the credit line in `outline.metadata["credit"]`). `wards=` matches
  e-Stat's levels (designated cities by ward or whole, Tokyo's 23 wards as 特別区部), and
  `distant_islands=` puts Tokyo's, Kagoshima's and Okinawa's distant islands in insets,
  in place, or leaves them out. The docs page is now "Japan Maps" (#76).

- `shinymapjp.prefectures(pref, source="n03")`: the prefectures made from the same
  N03 data, in the municipality maps' coordinates, so their borders and view box match
  `municipalities(pref)` and one view fits both. `pref` and `distant_islands=` work as
  in `municipalities()`. The default stays the Natural Earth map (#223).

- Docs: "Switching the map" on the Maps page, and the example
  `examples/app_switch_outline.py`: change the outline while the app runs by returning
  `Map(outline)` from `@render_map`, with `output_map()` left in the UI. "Switching the
  mode" shows building the map in `@render.ui` (#71, #254).

### Changed

- The `japan` sample map (and `shinymapjp.prefectures()`) puts Okinawa's inset at the
  lower right, where its frame ends at the right edge of Hokkaido. Okinawa (`"47"`) and
  its inset frame have new coordinates, and the view box is 1 unit wider, so a
  `view_box=` or an annotation placed over Okinawa needs new numbers (#116).

- `swatches()` for a `Count` mode shows the same values as a legend: 0, 1, … and a
  last column "≥ k" from which every count looks the same, where k is `max_count` or
  the last `aes.Indexed` entry. The extra column that looked like the one before it
  is gone (#124).

- **Breaking:** `Wash(...)` now starts blank: only the states you set have a look. A
  wash that leaves out `hover=` no longer thickens the border on hover, as a wash that
  left out `select=` already showed no selection. To change a few colors and keep the
  default hover and selection looks, start from the default wash (#170):

  ```python
  # Before: hover showed, a selected region looked like the others
  wc = Wash(shape=aes.Shape(fill_color="aliceblue"))

  # After: hover and selection keep the default look
  wc = default_wash.glaze(shape=aes.Shape(fill_color="aliceblue"))
  ```

  A `Wash` that sets `select=` and `hover=` looks the same as before.

- **Breaking:** `input_map()` and `output_map()` raise `ValueError` when `tooltips=`,
  `value=`, `layers=`, `Single(selected=)` / `Multiple(selected=)`, or an `aes.ByGroup`
  (in `aes=` or in the mode's `aes=`) names a region, group or layer the map does not
  have. Before, the name was ignored, so a typo went unnoticed. The message names the
  map, the argument and the unknown names: fix the spelling, or leave out the names the
  map does not have (`outline.regions` lists its region IDs, `outline.groups()` its
  group names). With `output_map(id)` given no outline, the check happens when
  `@render_map` (or `StillLife(map_id=)`) first draws the map, and the error is raised
  there (#169).

- `shinymap.kit.glaze` is renamed to `shinymap.kit.trace`, with the same arguments: it
  adds regions to an outline, like tracing extra lines onto a drawing. The old name
  still works but warns (`DeprecationWarning`) and will be removed in 0.6.0.

- shinymap requires shiny 1.7.0 or later (was 1.4.0), the first release with
  `@render.download_button` and `@render.download_link`. The examples and the sketch kit
  no longer use APIs deprecated in shiny 1.9.0: `ui.output_text_verbatim()` became
  `ui.output_code()` with `@render.code`, and `@render.download` became
  `@render.download_button` / `@render.download_link`, so they emit no
  `ShinyDeprecationWarning` (#187).

### Removed

- **Breaking:** `scale_sequential` no longer takes `neutral_color`; passing it raises
  `TypeError`. `scale_sequential` is the count scale: a region missing from `counts`
  counts as 0, so no region is "no data" and a "no data" color does not belong there.
  Before, it colored a map whose counts were all 0 (see Fixed). For data with missing
  values, use `scale_continuous`, whose `neutral_color` marks "no data" (#124).

### Fixed

- The `japan` sample map (and `shinymapjp.prefectures()`, which uses it by default)
  draws the Amami Islands as part of Kagoshima (`"46"`), not Okinawa (`"47"`). They
  stay in the inset frame with Okinawa. Nagashima and Shishijima are also Kagoshima's
  now, not Kumamoto's (`"43"`). Natural Earth codes these islands with the wrong
  prefecture; the build now follows 国土数値情報 N03 (#251).

- With `raw=True`, a Single input's value lists only the clickable regions: a click
  no longer adds a 0 for every annotation or overlay region (#124).

- `StillLife` draws underlay, overlay and annotation regions with their base look, as
  the browser does: a `Count`, `Cycle` or `Display` look from `aes.Indexed` no longer
  recolors them in static pictures (#124).

- `scale_sequential` with every count 0 colors each region with the palette's first
  color, the color of count 0, instead of a neutral gray. Map and legend now show the
  same color, and the legend shows no "no data" square, as for any count (#124).

- `scale_diverging` gives a value at the midpoint the middle color also when no value
  lies below the midpoint; it used to get the low color, unlike the legend (#124).

- `StillLife` draws colors and aes added with `.with_fill_color()` or `.with_aes()`
  after a wash's `build()`, as it does for `Map()`; they used to be left out (#236).

- On a server that runs several sessions in one process (such as Posit Connect or
  Posit Cloud), a map could be drawn, once it redrew, with the settings (outline, mode,
  colors) of whoever opened the app last. This happened when `output_map()` was built in
  `@render.ui` or in an `app_ui` that is a function of the request. As a consequence,
  data one user supplied to `output_map()` (such as tooltips) could appear on another
  user's map. Each session and each page now keeps its own `output_map()`
  settings, and `StillLife(map_id=)` uses the ones its session shows (#71).

- A map from `output_map()` built in `@render.ui` now redraws when `@render.ui` builds
  it again with new settings, such as another outline (#71).

## [0.4.1] - 2026-12-12

### Added

- shinymap ships a `py.typed` marker, so type checkers such as mypy read its type
  annotations in your code instead of treating the package as untyped.
- `shinymapjp` 0.1.0, a companion package with Japan's 47 prefectures:
  `tile_grid()` (equal cells, squares or hexagons, labels in Japanese or English) and
  `prefectures()` (true shapes, the `japan` sample map). Install it with
  `pip install shinymapjp`; see the docs page "Japan Prefecture Maps" (#178, #76).

### Breaking changes

- `input_map`, `output_map` and `Wash.build` raise `TypeError` for an `aes=` of the
  wrong type (a `dict`, a string, `aes.Indexed`, ...), as `Map(aes=)` already did. They
  used to accept it and ignore it silently. `aes.Indexed` belongs to the mode, e.g.
  `mode=Cycle(n=3, aes=aes.Indexed(...))`, and the message says so (#159).

### Fixed

- `update_map(id, tooltips=...)` on an `input_map`, without `value=`, keeps the current
  selection; it used to reset it to the initial one, because the browser resent the
  initial `value` (#155).
- With `aes.ByGroup` of `aes.Indexed` in the mode (e.g.
  `Count(aes=aes.ByGroup(g=aes.Indexed(...)))`), regions outside those groups show
  selection again: `input_map`, `output_map` and `StillLife` skip the selection overlay
  only for the regions an indexed aesthetic applies to, not for the whole map (#162).
- `StillLife` no longer writes an unresolved `PARENT` expression into the SVG
  (`stroke-width="PARENT.stroke_width + 1.0"` on hovered text): a `PARENT` expression
  over a property the parent leaves unset (`None`, such as text's stroke width) stays
  unset. `StillLife.aes()` and `resolve_region()` return `None` there, not the
  expression (#160).

## [0.4.0] - 2026-12-05

The breaking changes below follow from fixes, not redesigns.

### Breaking changes

- **Plural layer keys raise `ValueError`** (`overlays`, `underlays`, `annotations`) in an
  outline's `_metadata`, `Outline.merge_layers()` and `Map(layers=)`; the message names
  the singular key. In 0.3.0 they were silently ignored, which turned overlay regions
  into clickable main regions (#52).
- `Map().with_value()` validates its values like `Map(value=)` and `input_map(value=)`:
  floats, strings and negative values raise (#58).
- `import shinymap.geometry` raises the migration `ImportError` on import, not only on
  attribute access (#58).
- Removed public names nothing used (#151): `aes.ByType` (no API accepted it; `Wash`
  takes `shape=`, `line=`, `text=`), `shinymap.types.FillMap`, `Map.as_json()`,
  `Map.with_outline_metadata()`, and `AestheticConfig.aes_group`, `.fill_color` and
  `RegionState.group`. `resolve_region` and `preview_region` now resolve base, select
  and hover only; their group and fill-color layers ran in a different order from the
  maps (`Map(fill_color=)` is layered over `aes`).
- `Outline.from_svg()` raises `ValueError` naming the `id` and the file when two shape
  elements share an `id`, across element types too. Before, the later element silently
  replaced the earlier one. Auto-generated ids skip ids the SVG sets explicitly.

### Added

- A Gallery page on the docs site: small apps to copy, each one directory with `app.py`
  and `requirements.txt`, a picture drawn by shinymap and a "Try it in your browser"
  link (shinylive.io). Four use plain shapes (seat picker, color wheel, floor plan,
  flowchart); two use the sample maps (park finder, prefecture population) (#74, #119).
- A Maps vignette: the bundled sample maps and their limits, and how to make an outline
  from your own boundary data with mapshaper (#75).
- The README starts with what shinymap is and a seat-picker example (#87).

- `shinymap.swatches(mode=..., aes=...)` and `Wash(...).swatches(...)` draw one sample
  per kind of region (shape, line, text) and state (hovered or not, each value the mode
  can take), from the same `mode=` and `aes=` a map takes, so you can check the look
  before you run the app. Each sample is drawn by `StillLife`; it displays in Jupyter
  and Quarto (#143).

- `shinymap.outline.load_sample("world" | "us_states" | "japan")` loads sample maps
  bundled with the package (Natural Earth, public domain; works offline). Each has
  English names in `outline.metadata["names"]`, `japan` also Japanese ones.
- `aes.color.scale_continuous(values, region_ids, vmin=..., vmax=...)` colors data
  values such as populations or ratios: it takes floats, clamps to `vmin`/`vmax`, and
  gives regions without a value a neutral gray. `scale_sequential` stays the scale for
  counts (#63).
- `Map(fill_color={region_id: color})` and `MapBuilder.with_fill_color()` color regions
  by value, e.g. with a color scale's output, layered over `aes=` (#64).
- `StillLife(Map(...), map_id="result")` draws the map `@render_map` shows, with
  that `output_map()`'s outline, mode, wash and `aes`, so a static SVG matches the
  browser. Outside an app, `StillLife(Map(outline, ...))` uses `default_wash` or
  `wash=` (#70).
- `StillLife.to_svg(fit=True)` makes the SVG fill its container (`width`/`height`
  100%), for `ui.HTML()` or a page (#70).
- `shinymap.default_wash`: the library's default look as a `Wash`; `input_map`,
  `output_map` and `render_map` are its methods (#62).
- `Wash.build(..., mode=...)` and `StillLife` render indexed aesthetics (`Cycle` / `Count` /
  `Display` with `aes.Indexed`, also per group via `aes.ByGroup`) the same way the
  browser does: Cycle wraps, other modes clamp to the last entry, and indexed modes draw
  no selection layer (#50).
- `StillLife.to_svg()` draws the annotation layer on top of hover (#50).
- Documentation: Modes, Aesthetics and Layers pages; the figures on the site are drawn
  by shinymap when the site is built (#47, #48).
- The docs site publishes `llms.txt` (guide first, then the Python API by section) and
  `llms-full.txt` (every page in one file), and a Markdown copy of each page, for AI
  assistants.

### Changed

- The bundled palettes in `shinymap.aes.color` follow Color Universal Design (CUD)
  (#132). `QUALITATIVE` is now the Okabe–Ito palette without black (seven colors, was
  six), as in R's `palette.colors()`; `HUE_CYCLE_4` is gray, vermillion, yellow and
  blue (was gray, red, yellow, green). The sequential palettes, `SENTIMENT_3`,
  `LIKERT_5` and `PRIORITY_5` take their values from R's `hcl.colors()` ("Blues 3",
  "Greens 3", "Oranges", "Blue-Red 2", "OrRd"): darker sequential ends, and red–blue
  diverging palettes around a light gray. The binary palettes are unchanged. The
  TypeScript `palette.qualitative` and `palette.sequential` follow. The palettes are
  listed in the API reference and shown in the Aesthetics guide.
- **An aes entry inherits the properties it does not set** from the user's less
  specific entries (region → group → type → `__all`), then from the wash. Before, each
  entry was resolved against the wash alone, so a region entry dropped the group's,
  type's and `__all` looks; in particular `Map(fill_color=...)` erased the outlines set
  with `output_map(aes=...)` on the colored regions (#73).
- **A region in several groups takes properties from all of them**; on a conflict the
  group written later in `aes.ByGroup` wins. Before, only the first group in the
  outline's `_metadata.groups` applied (#79).

- The JavaScript bundle is React's production build, minified: `shinymap.global.js`
  goes from 1.17 MB to 211 KB (#59).
- The examples' CC BY-SA Japan map (`examples/data/`, `japan_prefectures.py`) is removed;
  `app_japan.py` and `app_stilllife.py` use `load_sample("japan")`, with English names
  in tooltips instead of romaji.

### Removed

- `shinymap-geo` is dropped from the plan. GIS features (projection, `geopandas`/`sf`
  integration, tiles, simplification, reading GeoJSON) are a non-goal: mapping libraries
  cover them, and shinymap's value is shapes as inputs. Build your own maps with
  mapshaper (see the maps vignette); `shinymapjp` covers Japan variants and
  municipalities.

### Fixed

- The wheel and sdist include the MIT `LICENSE` file; the package metadata gives the
  license as the SPDX expression `MIT` (#152).

- Docs promise only what `update_map` does: it sets an `input_map`'s selection with
  `value=`. Its `aes=` does not update the look yet, and on an `input_map` a
  `tooltips=` update without `value=` resets the selection (#155). The examples
  `app_update_map.py` and `app_update_simple.py`, which called keywords that do not
  exist, are removed. The `layers=` docstrings show the singular keys, and the
  `swatches` reference page shows its signature and example (#150).

- An `input_map` with an initial selection (`value=`, `Single(selected=)`,
  `Multiple(selected=)`, `Count(values=)`) sends it to the server before any click.
  Before, when the map mounted before Shiny was ready, `input.<id>()` could stay unset
  until the first click (#147).

- Region and group IDs with an underscore, such as `new_york`, keep their look in
  `input_map` and `output_map`: a per-region aes, `Map(fill_color=)`, a group in an
  Indexed look or in `layers=`. Before, the browser renamed them (`newYork`) and the
  look was silently dropped; `StillLife` was not affected (#148).

- `aes=aes.ByState(select=None)` and `hover=None` switch the state off for every
  region, as documented. Before, shapes and lines kept the wash's select and hover
  looks. `StillLife` no longer draws a hover layer when hover is off (#149).

- `StillLife` draws `fill_color=None` and `stroke_color=None` as "none", as the browser
  does. Before, it left the `fill` attribute out, so a region with no fill came out
  black (#144).

- `non_scaling_stroke` defaults to `False` everywhere, as the API docs say: stroke
  widths are in the outline's units and scale with the map. Before, a custom `Wash()`
  that left out a type (e.g. `Wash(text=...)` without `shape=`) drew that type with
  screen-pixel strokes in the browser. `StillLife` now honors `non_scaling_stroke=True`
  (`vector-effect="non-scaling-stroke"`), as the browser does; before, it ignored it, so
  its outlines could be thicker or thinner than the browser's (#141).

- Text regions (labels and interactive text) get no stroke unless one is set. Before,
  `input_map`/`output_map` drew a thin light outline around the letters and `StillLife`
  a thicker dark one. A `Wash(text=...)` that sets only part of the text look (e.g. the
  stroke) keeps the default text color, instead of taking the shape fill (#131).

- The browser draws regions in the outline's order, as `StillLife` does. Before, region
  IDs that look like integers (`"10"`–`"47"` on the `japan` sample map) were drawn
  before the others, because JavaScript objects put such keys first; where regions
  touch, the wrong neighbor could cover a border (#115).
- A `select` or `hover` look set for a region, group or type keeps the properties it
  leaves out from the less specific entries, as `base` does and as the Aesthetics guide
  says. Before, it replaced theirs, and the missing properties came from the wash: with
  `__all`'s select filled blue, a region's select that set only the stroke color was
  filled with the wash's light blue. The same holds for `Map(aes=...)` over
  `output_map(aes=...)`. A map whose more specific `select` or `hover` relied on the
  old rule may look different.
- `output_map` and `StillLife` draw a selected region like `input_map`: the base layer
  keeps the region's base look and the `select` look is drawn once, by the selection
  overlay, on top. Before, they applied `select` to the base layer as well, so a
  translucent `select` fill was laid over itself and hid the base color (#126).
- `output_map` with `Display(aes=aes.Indexed(...))` shows each region's value: no
  selection overlay is drawn over it, and the hover overlay builds on the value's look,
  as on `input_map` and in `StillLife`. Before, every region with a value above 0 was
  covered by the wash's select look, hiding the indexed colors (#126).
- `StillLife` draws no selection overlay for a selected region without a `select` look
  (such as a line with the default wash), as the browser does. Before, it drew the
  region's look a second time, darker where it is translucent (#128).
- A polygon's `points` given as an SVG string (`"0,0 10,0 5,8"`) in `Outline.from_dict()`
  is read as numbers. Before, it reached the browser split into characters and the
  polygon was not drawn; a polygon read back from JSON had the same problem (#100).
- `PARENT` in a `select` or `hover` look is relative to the region's base (for hover,
  to its selected look when selected), in the browser and in `StillLife`, as documented.
  Before, it was evaluated against the wash's `select` / `hover` when the wash set the
  property: base `stroke_width=10` with `select` `PARENT.stroke_width + 1` gave 2, not 11
  (#82).
- `Single(allow_deselect=False)` is honored: clicking the selected region keeps it
  selected (#27, #61).
- `Count(max_count=...)` caps the indexed aesthetic, in the browser and in `StillLife`;
  before, it had no effect (#53).
- The selection and hover overlays use each region's own `select` / `hover` looks, and a
  region's `hover=None` turns its hover off; before, they used the `__all` looks (#57).
- `output_map(..., mode=Display(clickable=True))` without an outline keeps its mode and
  click input when `@render_map` supplies the outline (#56).
- `@render_map` returning `Map(outline)` draws the outline's overlay, underlay and
  annotation regions; before, only main regions were sent, so they disappeared.
  `output_map(layers=...)` and `Map(layers=...)` now both merge key by key into the
  outline, and an outline given to `Map()` takes precedence over `output_map()`'s (#70).
- `StillLife` takes a region's group look from the first group that has an entry, as
  the browser does; before, a group without an entry hid a later one (#79).
- A region entry for a region whose ID starts with `_` (e.g. `_border`) now applies in
  the browser; JS skipped it, while `StillLife` used it (#83).
- `Outline.viewbox()` and `Path.bounds()` give the exact bounds of SVG paths. Relative
  commands (`h`, `v`, `l`, ...), `H`/`V`, implicit repeats and arcs were misread, and
  curves were bounded by their end points only, so a computed viewBox could cut regions
  off (#86).
- `StillLife.to_svg()` draws line regions (`path_as_line`) without fill, as the browser
  does (#70).
- A wash's `output_map()` without an outline applies its look when `Map(outline)` sets
  no `aes`; before, the map fell back to the browser's built-in look (#70).
- Values accept numpy integers and bools (converted to `int`), so values built from a
  pandas DataFrame work (#58).
- A click on an `input_map()` right after the page loads is no longer reset to the
  initial value by the bridge's retry that waits for Shiny (#51).
- The API reference pages (and `llms-full.txt`) for `input_map`, `output_map` and
  `render_map` show their signature, parameters and an example; before, they showed only
  the name. They also say what `input.<id>()` gives in each mode and how the map fits its
  box (#99).
- `StillLife.to_svg()` no longer draws annotation regions in the base layer, and draws
  selection copies only for base-layer regions (#50).

## [0.3.0] - 2026-11-22

### Breaking changes

- **`geometry` → `outline`**: `Geometry` is now `Outline`, `shinymap.geometry` is now
  `shinymap.outline`, and the `geometry` parameter of `input_map()`, `output_map()` and
  `export_svg()` is now `outline`.
  Importing from `shinymap.geometry` raises an `ImportError` that names the replacement.
- **SVG element classes moved to `shinymap.svg`** (`Circle`, `Path`, `Line`, ...).
  Old import paths raise an `ImportError` with migration instructions.
- **Layer keys are singular**: `overlay`, `underlay`, `hidden` (was `overlays`,
  `underlays`) in metadata and `layers=`. `Outline` accessors are `overlay_ids()`,
  `underlay_ids()` and `hidden_ids()`.
- **`Map(active=...)` removed**: selection is derived from `value > 0`. On the builder,
  `with_active()` is removed and `with_geometry_metadata()` is now `with_outline_metadata()`.
- `input_radio_buttons()` and `input_checkbox_group()` also take `outline` (was `geometry`).
- **Top-level API reorganized**:
  - `wash()` is now the class `Wash`; `configure_theme()` is removed (use `Wash`).
  - `shinymap.color` and `shinymap.linestyle` moved to `shinymap.aes.color` and
    `shinymap.aes.line`.
  - `MapBuilder`, `MISSING`, `BaseAesthetic`, `WashConfig` and `WashResult` are no longer
    exported from `shinymap`; import them from `shinymap.types`.
  - The `DEFAULT_*_AESTHETIC` constants are removed; defaults come from `Wash`.
- **SVG conversion moved**: `shinymap.geometry.convert` and the converter app are now in
  `shinymap.kit` (`kit.convert`, `python -m shinymap.kit.sketch`); `from_svg` / `from_json`
  are `Outline.from_svg()` / `Outline.from_json()`.
- `Map(aes=...)` no longer accepts a raw dict; pass `aes` objects.
- Initial values passed to `Map()` / `input_map()` must be non-negative integers;
  negative or float values now raise.

### Added

- `output_map(mode=Display(...))`: display mode with `clickable=True` to emit clicks
  (optionally to a custom `input_id`) and `aes.Indexed` for value-to-color mapping.
- `input_map(raw=True)` returns the `dict[str, int]` value in every mode.
- Annotation layer, rendered above hover and selection (#7).
- `Outline.move_layer()` and `Outline.move_group()` for assigning layers and merging
  regions fluently.
- `StillLife` for inspecting resolved aesthetics outside a Shiny session, and
  `StillLife.to_svg()` for static SVG export.
- `shinymap.kit`: `python -m shinymap.kit.sketch` converts an SVG into an outline
  (rename, groups, layers, and marking stroke-only paths as lines) and generates the
  Python code to reproduce it; `python -m shinymap.kit.caption` writes a reference SVG
  with region IDs overlaid.

### Fixed

- `input_map()` and `output_map()` work inside Shiny modules (ids are resolved
  through the module namespace) (#8, #10).
- `output_map()` without an `outline` no longer raises `AttributeError`.

## [0.2.2] - 2025-12-28

### Added

- `Map()` and `MapBuilder.with_aes()` now accept `aes.ByGroup`, `aes.ByState`, and `aes.Shape` directly
  - Previously only accepted raw dict format
  - Enables cleaner API: `Map(aes=aes.ByGroup(region1=aes.Shape(fill_color="#fff")))`

### Fixed

- Fix aes merging in `_apply_static_params()` to preserve `lines_as_path` entries from `output_map()`
  - User-provided aes from `Map()` now properly merges with static aes containing `lines_as_path` data
  - Ensures divider lines and other path-as-line regions retain correct aesthetics

## [0.2.1] - 2025-12-28

### Fixed

- Fix ruff linting errors (import sorting, unused imports, line length)
- Add missing `warnings` import in `geometry/_loader.py`
- Fix mypy type errors with proper annotations and `# type: ignore` comments
- Format Python files with ruff format
- Format JS files with Prettier

## [0.2.0] - 2025-12-28

### Added

- **Aesthetic system**: New `aes` module with `ByState`, `ByGroup`, and `Indexed` classes for declarative styling
  - `aes.ByState()`: Define aesthetics for different interaction states (base, hover, select, active)
  - `aes.ByGroup()`: Apply different aesthetics to different region groups
  - `aes.Indexed()`: Multi-state aesthetics for Cycle/Count modes with indexed arrays
- **Mode classes**: `Single`, `Multiple`, `Cycle`, `Count` classes replace string-based mode configuration
  - Each mode class accepts an optional `aes` parameter for customization
  - `Cycle(n=4, aes=aes.Indexed(fill_color=[...]))` for visual state cycling
  - `Count(max_count=10, aes=aes.Indexed(fill_color=[...]))` for count visualization
- **Layer system**: Support for underlays, overlays, and hidden layers in geometry
  - Automatic detection of layer types from region ID prefixes (`_underlay_`, `_overlay_`, `_hidden_`)
  - `path_as_line()` method to mark regions containing line paths for stroke-only rendering
- **`wash()` utility**: Transform raw aesthetic dicts into properly structured `aes.ByState` objects
- **Polymorphic elements**: `Element.from_dict()` for flexible element creation from dictionaries

### Changed

- **Refactored UI functions**: `base_input_map()` and `base_output_map()` now accept `aes` as proper objects
- **Nested props structure**: TypeScript types updated to match Python's hierarchical aesthetic model
- **Layered rendering in React**: InputMap and OutputMap now render underlays, base regions, overlays, selections, and hover in correct order

### Fixed

- Cycle mode now properly cycles through indexed colors
- Count mode properly clamps/wraps to indexed aesthetic arrays
- Selection layer correctly skipped when `aesIndexed` is present (avoids double-rendering)

## [0.1.0] - Initial Development

- Basic InputMap and OutputMap components
- Single/Multiple selection modes
- Hover highlighting
- Python Shiny bindings

