# Project Specification

This repository hosts a reusable React map renderer (SVG path based) and language-specific adapters for Shiny (Python now, R later).

## Core Philosophy: Visual Input Components First

shinymap provides **visual alternatives to standard HTML form inputs**:
- `input_map(mode="single")` → Visual radio buttons (select one region)
- `input_map(mode="multiple")` → Visual checkboxes (select multiple regions)
- `input_map(mode="count")` → Visual counter/range input (click to increment with visual feedback)

Additionally, `output_map` provides simplified statistical visualizations (choropleths, categorical coloring) with a declarative API.

## Overarching Goals

- Deliver interactive input/output maps where arbitrary regions (defined by SVG paths) can be clicked, hovered, and styled. Geometry is intentionally generic; no hardwired geography-specific logic lives in the core.
- Publish a Shiny for Python package (`shinymap`) that bundles the frontend so users can `pip install` and go—no knowledge of the React internals required.
- Keep the design generic: any tabular dataset plus a path JSON can drive the map. The core ships three sample maps (world, US states, Japan); richer geography (Japan variants, municipalities) lives in separate asset packages such as `shinymapjp`.
- License everything under MIT and keep dependencies MIT-compatible.
- Preserve a clean separation between map rendering logic and dataset-specific geometry/assets.
- Maintain a **React core library** as the foundation, with parallel bindings for **R Shiny** and **Python Shiny** (not "JavaScript first, then port").

## React Map Package

**Audience:** plain TypeScript/JavaScript apps and the Shiny adapters.

- Provide input and output map primitives capable of: click selection, hover highlighting, configurable fills (highlight/choropleth), and tooltip display.
- Tooltips are static by default. They may be replaced by a new payload from the server, but there is no hover event emission.
- Ship as an npm package with ESM build + type declarations. Follow standard semver versioning.
- Expose a clear public API; do not rely on internal directory structure (e.g., `srcts` is an implementation detail).
- Keep code idiomatic, concise, and readable—prioritize clarity over cleverness and document non-obvious logic.
- The project is pre-1.0.0; breaking changes are acceptable while optimizing for clarity and performance. Do not add backward-compatibility shims; a removed or renamed public module raises an `ImportError` that names its new place (constitution IV). What is still accepted from earlier versions: the JS `LegacyAesConfig` (flat `base`/`select`/`hover`/`group`, for plain React use) and v0.x string regions in outline JSON.
- Geometry assets should be swappable: component APIs accept arbitrary path dictionaries keyed by region IDs. The core package (`shinymap`) ships three small sample maps (see Geometry & Assets); larger or more detailed datasets live in separate asset packages.
- Accessibility: hover-only feedback is acceptable for the initial release. Keyboard navigation to be addressed in the next iteration.

### Current Input/Output API philosophy

**Internal unified count model**:
- Input maps internally use `{region_id: count}` representation with `cycle` (how counts advance) and `maxSelection` (cap on non-zero regions)
- Mode values provide convenient presets: `single` → toggle + maxSelection 1; `multiple` → toggle + unlimited; `count` → increment + unlimited
- This unified internal model enables flexible mode switching and consistent color mapping

**External ergonomic APIs**:
- Python Shiny adapters provide mode-appropriate return types:
  - `input.map_id()` returns `str | None` for single mode
  - `input.map_id()` returns `tuple[str, ...]` for multiple mode (as `ui.input_checkbox_group` does)
  - `input.map_id()` returns `dict[str, int]` for count mode
- R Shiny (planned): character scalar/vector for single/multiple, named integer vector for count
- React: JavaScript objects/arrays following standard patterns

**Mode Classes** (v0.2.0+):
Mode configuration uses class instances instead of string literals for better customization:

```python
from shinymap import input_map, output_map
from shinymap.mode import Single, Multiple, Cycle, Count, Display

# Basic modes (equivalent to mode="single" / mode="multiple")
input_map("id", outline, mode=Single())
input_map("id", outline, mode=Multiple())

# Cycle mode: finite state cycling (0 → 1 → 2 → 3 → 0)
input_map("id", outline, mode=Cycle(n=4))

# Count mode: unbounded or capped counting
input_map("id", outline, mode=Count())          # Unbounded
input_map("id", outline, mode=Count(max_count=10))  # Look capped at 10

# Display mode for output_map: hover-only, values index into aesthetics
output_map("id", outline, mode=Display(aes=aes.Indexed(
    fill_color=["whitesmoke", "lightblue", "steelblue", "navy"]
)))

# Display mode with click events
output_map("id", outline, mode=Display(clickable=True, input_id="clicked"))

# With initial values
input_map("id", outline, mode=Single(selected="region_a"))
input_map("id", outline, mode=Multiple(selected=["a", "b"]))
input_map("id", outline, mode=Count(values={"a": 3, "b": 5}))

# With indexed aesthetics for visual feedback
from shinymap import aes
CYCLE_COLORS = ["#e2e8f0", "#fecaca", "#fef08a", "#bbf7d0"]
input_map("id", outline, mode=Cycle(n=4, aes=aes.Indexed(fill_color=CYCLE_COLORS)))
```

**Styling** (v0.2.0 - Hierarchical Aesthetic System):

The aesthetic system uses a hierarchical structure with state-based and group-based configuration:

```python
from shinymap import aes

# State-based aesthetics (base, hover, select states)
style = aes.ByState(
    base=aes.Shape(fill_color="#e2e8f0", stroke_color="#94a3b8"),
    hover=aes.Shape(stroke_color="#1e40af", stroke_width=2),
    select=aes.Shape(fill_color="#3b82f6", stroke_color="#1e40af"),
)

# Group-based aesthetics (different regions get different styles)
style = aes.ByGroup(
    __all=aes.Shape(fill_color="#e2e8f0"),  # Default for all regions
    tokyo=aes.Shape(fill_color="#fecaca"),   # Override for specific region
    _dividers=aes.Line(stroke_color="#666"),  # Line regions
)

# Indexed aesthetics for count/cycle modes
style = aes.Indexed(
    fill_color=["#e2e8f0", "#bfdbfe", "#60a5fa", "#2563eb"],  # Array indexed by count
)
```

**Type-safe aesthetic builders**:
- `aes.Shape()`: For filled regions (fill_color, fill_opacity, stroke_color, stroke_width, stroke_dasharray)
- `aes.Line()`: For stroke-only regions (stroke_color, stroke_width, stroke_dasharray)
- `aes.Text()`: For text elements (fill_color, fill_opacity, stroke_color, stroke_width, stroke_dasharray); font size and family belong to the outline's text element, not to the aesthetic
- `aes.ByState()`: Combines base/hover/select states
- `aes.ByGroup()`: Per-region or per-group overrides
- `aes.Indexed()`: Array-indexed aesthetics for count/cycle modes
- `aes.line.solid`, `aes.line.dashed`, `aes.line.dotted`, `aes.line.dash_dot`: line style constants for `stroke_dasharray`

**Stroke widths** are in the outline's (viewBox) units by default; `non_scaling_stroke=True`
keeps them in screen pixels (`vector-effect="non-scaling-stroke"`), in the browser and in
`StillLife` alike. The library defaults (`aes/_defaults.py`), the default wash and the JS
default all leave it `False` (#141).

**Precedence**: for each region and each state (base, select, hover), the most
specific entry wins: region ID › group › type (`__shape`, `__line`, `__text`) › `__all`.
It wins **property by property**: a property an entry does not set comes from the
user's next less specific entry, and only then from the wash. So
`ByGroup(north=Shape(stroke_color=...), r7=Shape(fill_color=...))` gives `r7` both. A
region in several groups with entries takes properties from all of them; on a conflict
the group written **later in `ByGroup`** wins (the order of `_metadata.groups` does not
matter). When `Map(aes=...)` is layered over `output_map(aes=...)`, the groups `Map()`
sets count as written after `output_map()`'s, so they win. Python gives a region its own
merged entry in the payload when the group entry cannot stand in for it (several groups
with entries, or a line/text region: group entries are resolved as shapes), because JS
looks up one entry per region. `__all` passes properties only to the element
type it is written for (a `Line` reaches line regions, not shapes); a region's own entry
always applies. Exception: if the wash has no default for a type (e.g. a custom
`Wash(shape=...)` without `line=`), regions of that type have no type entry and fall back
to `__all`, whatever it is written for (#81). Text is the exception to that exception:
the payload always has `__text`, and its base is completed from the library's text
defaults (`aes/_defaults.py`: a fill, no stroke), because JS has no text defaults and
would fill the gaps from its shape defaults. So text has no stroke unless one is set,
and a wash that sets part of the text look keeps the default text color for the rest
(#131). Per state the layering rules of `Map()` over `output_map()` apply
(`select`/`hover`, like `base`, inherit field by field). This is
done in Python (`WashConfig.apply`); the payload carries complete entries and JS picks
the most specific one: the region's own entry, else the first group holding the region
that has an entry, else the type, else `__all`. `StillLife` looks up the same way.
- A single aesthetic or `ByState` passed as `aes=` (and `ByGroup(__all=...)`) counts as
  `__all` and also as the type entry it is written for (`Shape`/`Path` → `__shape`,
  `Line` → `__line`, `Text` → `__text`), so it overrides the wash's type default.
- The JS base layer, the selection and hover overlays, and `StillLife` all use this
  lookup. A region's own `select`/`hover` is used for its overlays, and its
  `hover=None` turns its hover overlay off.
- A selected region is drawn twice: the base layer with its base look, and the
  selection overlay with its `select` look on top, whose relative values (`PARENT`) are
  resolved against that base. The select look is not applied to the base layer, so a
  translucent `select` fill tints the base. `input_map`, `output_map` and `StillLife`
  draw it the same way (#126). Indexed modes (`Cycle`, `Count`, `Display` with
  `aes.Indexed`) show the value in the base look and draw no selection overlay, for the
  regions the indexed aesthetic applies to; with `aes.ByGroup` of `aes.Indexed`, the
  other regions get the selection overlay as usual (#162). A
  region whose `select` is `None` (lines, with the default wash) gets no selection
  overlay either. `tests/test_renderer_parity.py` checks that the three draw alike (#128).
- `aes=` takes aes objects only (`aes.ByGroup`, `aes.ByState`, or one aesthetic such as
  `aes.Shape`); anything else, such as a plain `dict`, a string or `aes.Indexed` (which
  belongs to the mode), raises `TypeError`. This holds for `Map(aes=)`, `input_map`,
  `output_map` and `Wash.build` (#159).

**Hover implementation**:
- Hover aesthetics come from `aes.ByState(hover=...)`, resolved per region (see Precedence)
- Rendered as separate overlay layer on top of all regions (solves SVG z-index border visibility)
- `pointer-events: none` ensures clicks pass through to base regions
- Snake_case keys in Python automatically converted to camelCase for React

### Packages and scope

**Core library** (current development):
- `packages/shinymap/js`: React components (InputMap/OutputMap) using SVG paths; geometry-agnostic
- `packages/shinymap/python`: Shiny for Python bindings; mirrors the JS API and ships prebuilt assets + the sample maps
- `packages/shinymap/r` (planned): Shiny for R bindings following the same philosophy

**Asset packages** (separate packages in this repository): `packages/shinymapjp` ships Japan variants and municipalities (#76). There is no geographic extension: GIS features (projection, `geopandas`/`sf` integration, tiles, simplification, reading GeoJSON) are a non-goal, because mapping libraries (Leaflet, plotly, pydeck) cover them and shinymap's value is shapes as inputs.

## Geometry & Assets
- The core package ships three sample maps, loaded with `shinymap.outline.load_sample("world" | "us_states" | "japan")` (Natural Earth, public domain; built by `scripts/sample_maps/` with mapshaper). They are plain shape data; the core has no geographic logic.
- Own maps: GeoJSON → mapshaper (project, simplify, set the ID field) → SVG with ids → `Outline.from_svg()`. See [docs/vignettes/maps.qmd](../docs/vignettes/maps.qmd).
- `shinymapjp` (a separate package) ships Japan variants and municipalities (#76), and prefecture outlines from the same N03 data in the same coordinates (`prefectures(source="n03")`, #223). Keep the core generic.
- Allow consumers to supply alternative geometry/path collections via the API.

### Outline utilities (`shinymap.outline`, `shinymap.kit`)

`shinymap.outline` holds the `Outline` class, which reads shapes, transforms them and
writes shinymap's JSON format; `shinymap.kit` holds the tools for preparing an SVG.
`shinymap.geometry` (before 0.3.0) and `shinymap.outline.converter` raise an
`ImportError` that names their new place.

**JSON Format** (v0.x and v1.x):

Shinymap supports two JSON formats:

**v0.x format**: String-based paths
```json
{
  "_metadata": {
    "viewBox": "0 0 100 100",
    "source": "Custom SVG",
    "license": "MIT"
  },
  "region_01": ["M 10 10 L 40 10 L 40 40 L 10 40 Z"],
  "region_02": "M 50 10 L 80 10 L 80 40 L 50 40 Z",
  "hokkaido": [
    "M 0 0 L 100 0 L 100 100 Z",
    "M 200 0 L 300 0 L 300 100 Z"
  ]
}
```

**v1.x format** (polymorphic elements): Element objects with type information
```json
{
  "_metadata": {
    "viewBox": "0 0 100 100"
  },
  "circle_region": [{"type": "circle", "cx": 50, "cy": 50, "r": 30}],
  "rect_region": [{"type": "rect", "x": 10, "y": 10, "width": 30, "height": 20}],
  "path_region": [{"type": "path", "d": "M 0 0 L 100 100"}],
  "text_label": [{"type": "text", "x": 50, "y": 50, "text": "Label"}]
}
```

**Polymorphic Element Types** (v0.2.0):
- `Circle`: cx, cy, r
- `Rect`: x, y, width, height, rx, ry
- `Ellipse`: cx, cy, rx, ry
- `Path`: d (path data)
- `Polygon`: points (a list of numbers `[x1, y1, x2, y2, ...]`, or an SVG points string `"0,0 10,0 5,8"`)
- `Line`: x1, y1, x2, y2
- `Text`: x, y, text, font_size, font_family, font_weight, font_style, text_anchor, dominant_baseline

All element types support optional aesthetic attributes (fill, stroke, stroke_width) which are preserved for SVG export but NOT used by shinymap for interactive rendering.

**Key points**:
- v0.x format: Each region ID maps to **either a string or a list of strings**
- v1.x format: Each region ID maps to **a list of element objects**
- Both formats are automatically detected and supported throughout the stack
- `Outline.from_dict()` / `Outline.from_json()` read both; `Outline.from_svg()` and `to_dict()` give v1.x

**Loading and transforming** (`Outline`; every transformation returns a new instance):

```python
from shinymap import Outline

outline = Outline.from_svg("map.svg")   # ids from the SVG; elements without one get auto-generated IDs
outline = Outline.from_json("map.json")
outline = Outline.from_dict(data)

outline = (
    outline
    .relabel({"tokyo": "path_1", "hokkaido": ["path_2", "path_3"]})  # rename / merge
    .move_layer("overlay", "_border")      # main, underlay, overlay, annotation, hidden
    .path_as_line("_dividers")             # draw these regions stroke-only
    .update_metadata({"source": "Custom", "license": "MIT"})
)
outline.to_json("map.json")
```

`Outline.from_svg()` raises `ValueError` if two elements share an `id`.
`shinymap.outline.export_svg(outline, path)` writes the outline back to SVG with the
attributes it was read with (`StillLife.to_svg()` draws shinymap's look instead).

**Preparing an SVG** (`shinymap.kit`):
- `convert(input_path, output_path, relabel=, overlay_ids=, underlay_ids=, hidden_ids=, annotation_ids=, lines_as_path_ids=, metadata=)`: one-shot conversion from SVG or JSON to final JSON, for scripts.
- `apply_mapping(outline, mapping)`: the same from a `{"groups": ..., "layers": ...}` mapping; `generate_code(...)` writes the matching Python code.
- `describe(outline)` and `trace(outline, regions)`: labels at region centers, added as regions (`glaze` is the old name of `trace`; it warns and goes in 0.6.0).
- `uv run python -m shinymap.kit.caption input.svg -o labeled.svg`: a reference SVG with ID labels.
- `uv run python -m shinymap.kit.sketch [-f FILE]`: an interactive app to relabel regions, assign layers, edit metadata, infer the mapping from an existing result, and download the JSON and the Python code.

## Shiny for Python (`shinymap`)

- Bundle the prebuilt JS/CSS assets plus the three sample maps so `pip install shinymap` is ready to use out of the box.
- Provide helpers (`input_map`, `output_map`, `Map` / `render_map`) that hide the React layer completely.
- Core (`App(app_ui, server)`) and Express (`shiny.express`) apps are both supported
  (spec 008). In Express, `output_map(...)` is written as `with output_map(...):`
  around the one `@render_map` with its ID; anything else the block would display (UI
  elements, bare expressions) raises `TypeError`, while code that displays nothing
  (assignments, helper functions, reactive calcs and effects) may sit in it. The
  render function reads that run's settings from the registry, which keeps each
  session's own (#71). `render_map` is a Shiny `Renderer` (#245) whose
  `auto_output_ui()` is `output_map(<id>)` of its wash: on its own in Express it draws
  with `Display()`, the outline from `Map(outline)`, sized by `express.output_args`.
- Input components surface their state via the declared Shiny input ID with mode-appropriate return types (see External ergonomic APIs above).
- Server helpers should minimize boilerplate while staying explicit and readable.
- Input helpers expose the same internal unified model as the JS component: values are `{id: count}` map internally, but the Python API returns mode-appropriate types (`str | None`, `tuple[str, ...]`, or `dict[str, int]`).
- Define JSON payload schema for the React output: regions config, fills, static tooltips, value dict, optional colorbar metadata.
- State flow: the input component calls `Shiny.setInputValue(id, value)` for selections. The server sends updated payloads (including the value dict for selection state) to the output component. Hover is purely visual. Selection is derived from `value > 0`.
- Package requirements: MIT license, semver, Python ≥3.12, dependencies (`shiny>=…`). Ship wheel + sdist artifacts for PyPI.

### Color Scaling Utilities

Provide built-in color scaling functions for common statistical visualization patterns:

- **`scale_sequential(counts, region_ids, palette=SEQUENTIAL_BLUE, max_count=None)`**: Maps count data to sequential color scales (light to dark). It belongs to the unified count model: a region missing from `counts` counts as zero and gets `palette[0]`, so unclicked regions of a Count input look the same as count 0, also when every count is 0 (then every region is `palette[0]`). Counts have no logical null (a missing key is 0, as `value_counts()` leaves out zeros, and `input_map` values are always ints), so it takes no `neutral_color` and its legend never shows "no data"; data with unknown values uses `scale_continuous`. Uses continuous color interpolation for smooth visual feedback. The `max_count` parameter allows fixed scaling for interactive visualizations.

- **`scale_continuous(values, region_ids, palette=SEQUENTIAL_BLUE, vmin=None, vmax=None)`**: Maps data values (floats, e.g. populations or ratios) to the same sequential palettes. `vmin` / `vmax` set the range (values outside are clamped). Regions without a value (missing, `None`, NaN) get `neutral_color`, keeping "no data" distinct from the lowest value. Kept separate from `scale_sequential` because counts treat "missing" as zero while data treats it as unknown.

- **`scale_diverging(values, region_ids, low_color, mid_color, high_color, midpoint=0.0)`**: Maps numeric values to diverging color scales (red-gray-blue style) for positive/negative data. A value at the midpoint takes `mid_color`, also when no value lies below (or above) it. Regions without a value (missing, `None`, NaN) get the same "no data" color as `scale_continuous` (`NEUTRALS["fill"]`), not `mid_color`; it takes no `neutral_color=` (the name and the no-data look are open in #286) (#259).

- **`scale_qualitative(categories, region_ids, palette=QUALITATIVE, neutral_color=...)`**: Maps categorical data to distinct colors, cycling through the palette if needed. Categories are all names (`str`) or all numbers (class codes); colors go in sorted order (names alphabetically, numbers by value), and a mix raises `ValueError`. Regions without a category (missing, `None`, NaN) get `neutral_color` (#259).

Each scale returns `{region_id: color}`, which `Map(fill_color=...)` takes directly (see Static vs Dynamic Parameters). The result is a `dict` subclass that also records what made the colors (palette or low/mid/high colors, range or midpoint, category-to-color mapping, neutral color, and whether a region got it; `scale_sequential` has none), so `Legend()` draws the key without the author typing the range or palette again (#124). Every use as a dict is unchanged; a dict built from it (`{**colors}`) is a plain dict and does not carry the scale.

### Legend (#124)

`Legend(*, title=None, labels=None, no_data=True, side="right")`, passed as `legend=` to `input_map`, `output_map`, `Map` or `Wash.build`, draws a key beside the map. The drawing grows on one side (right, or bottom) and the legend sits in the added area, so it never overlaps a region, an inset or a frame.

`Legend` takes no colors: it shows what the map is colored with, the scale the map's `fill_color=` colors came from if there is one, otherwise the looks of the map's mode (below). `MapBuilder.with_fill_color()` (and so `Map(fill_color=...)`) keeps the scale of a `scale_*` result in `MapBuilder._scale`; the legend is laid out when the payload (or `StillLife`) is built, from that draw's scale. So `output_map(..., legend=Legend(title=...))` written once follows every `@render_map` redraw, and a `Map(legend=...)` replaces the `output_map`'s, as `aes` does. A map that draws a legend and whose `fill_color=` layers colors from two different `scale_*` calls raises `ValueError` when drawn (the legend cannot tell which scale to show); without `legend=` such a map draws as before, with no error or warning. The same scale twice, or a plain dict layered over it, keeps the scale. Scales compare without "whether a region got the neutral color", so one scale's colors given in parts (e.g. the same `scale_*` call over two lists of regions) are one scale, and the legend shows "no data" if any part had it. A legend on a map with neither a scale nor a mode with looks raises `ValueError` saying to color the map with a `scale_*` function or give the mode an `aes.Indexed`. `labels=` is checked against the source when the map is drawn.

- Value scales (`scale_continuous`, `scale_sequential`, `scale_diverging`): a strip of 7 squares sampled along the palette (low at the bottom, or on the left), labeled at both ends and at up to 3 round values between (1, 2, 2.5 or 5 × 10^k, none within 15% of an end); a diverging strip runs low → mid → high and labels the midpoint. A zero-width range (every value the same) gives one square in the color the map gives those values: `palette[0]` for `scale_sequential` (all counts 0), `mid_color` for `scale_diverging`, `palette[-1]` for `scale_continuous`. `labels={value: text}` replaces the default labels.
- `scale_qualitative`: one square per category in the scale's (sorted) order, a number shown as `str()` of it; `labels={category: text}` renames, keyed by the category as given (`{1: "..."}` for category 1).
- A "no data" square in the neutral color when some region got it, unless `no_data=False`.
- No scale in `fill_color=`: the map's own mode. One square per value a region can take, each with the resolved look of a shape region with that value (the selection look layered on, or the `aes.Indexed` entry), from the same lookup as `StillLife`: the same values as swatches (one function in `shinymap.mode`): `Cycle(n)` 0 … n−1; `Count` 0 … k−1 and "≥ k", where k is `max_count` or the last `Indexed` entry (1 without one), as every higher count looks the same (`max_count` caps the look, not the count, so the last square of `Count(max_count=m)` reads "≥ m"); Single/Multiple "not selected", "selected"; `Display(aes=aes.Indexed(...))` one per entry. `labels=[...]` renames the values in order. A `Display` without `Indexed`, or an `Indexed` that differs by group (`aes.ByGroup`), raises `ValueError`.

The legend is part of the drawing, not a separate element: its squares (`Rect`) and labels (`Text`) are regions with IDs starting `_legend`, in the `annotation` layer (drawn on top, not clickable), each with its own aes entry. A square takes the map's shape base look (stroke) with the scale's color as fill, so it matches a region of that color; labels take the text base look. They are added after the #169 name checks and never appear in `main_regions()`, tooltips or input values (a Single click resets the clickable regions only, not every region). If an outline region ID already starts with `_legend`, the legend's IDs take one more `_` in front (`__legend…`, `___legend…`) until none does, so they never collide with the author's regions and the legend never raises for an ID.

Sizes follow the map's viewBox: unit `u = max(width, height) / 25`, square `u`, font `0.7 u`, title `0.8 u`, so the same call gives the same proportions on any map. Label widths are estimated (0.6 em per Latin character, 1 em per CJK character), since Python has no font metrics.

`StillLife` draws the non-interactive layers (underlay, overlay, annotation) with the base look only, as the JS components do, so an `aes.Indexed` mode does not recolor them.

All utilities use the internal `lerp_hex()` helper for color interpolation. Pre-defined palettes (QUALITATIVE, SEQUENTIAL_*, BINARY_*, HUE_CYCLE_4, SENTIMENT_3, PRIORITY_5, LIKERT_5) are provided but customizable. Every bundled palette follows Color Universal Design (CUD): it stays distinguishable under protanopia, deuteranopia and tritanopia, no two colors differ only by red versus green, and ordered palettes get darker at every step. Values come from established sources: Okabe–Ito for qualitative and R's `hcl.colors()` for sequential and diverging palettes (design rules: Zeileis & Murrell 2023, "Coloring in R's Blind Spot", The R Journal). A palette is used from index 0 and its index → color mapping must read naturally; which state a region starts in belongs to each study's design (`value=`), not to the palette.

### Wash API (v0.2.0)

`Wash()` creates themed map functions with consistent default aesthetics:

```python
from shinymap import Wash, aes

wc = Wash(
    shape=aes.ByState(
        base=aes.Shape(fill_color="#e2e8f0", stroke_color="#94a3b8"),
        hover=aes.Shape(stroke_color="#1e40af", stroke_width=2),
        select=aes.Shape(fill_color="#3b82f6"),
    ),
    line=aes.Line(stroke_color="#666", stroke_width=1),
)

wc.input_map("region", outline, mode="single")
wc.output_map("display", outline)
# wc.render_map decorates the server function; wc.build() feeds StillLife
# In Express: with wc.output_map("display", outline): @wc.render_map def display(): ...
```

A `Wash` starts blank (#170): a state it does not set (`select`, `hover`) has no look,
the same as one set to `None`, and a property it does not set falls back to a plain
built-in value (`aes/_defaults.py`), not to the library default. The library defaults
are themselves a wash, `shinymap.default_wash`: the top-level `input_map`, `output_map`
and `render_map` are its methods, and `default_wash.build()` gives a static picture with
the default look.

`wash.glaze(shape=, line=, text=)` returns a new wash that starts from `wash` (which is
not changed), for users who change a few colors and keep the rest of the default look.
It takes the same values as `Wash()` and lays them over the wash state by state,
property by property, with the same rule as `Map(aes=)` over `output_map(aes=)`: a
property it sets replaces the wash's, the others are kept; a state it leaves out keeps
the wash's look; a state set to `None` has no look; a kind it leaves out is kept.
`default_wash.glaze(shape=aes.Shape(fill_color=...))` keeps the default select and
hover looks.

**Benefits**:
- Consistent styling across multiple map components
- Separates aesthetic configuration from map creation
- IDE autocomplete for aesthetic properties
- Type-safe aesthetic composition

### Static Analysis with StillLife (v0.3.0)

The `StillLife` class provides static aesthetic analysis and SVG export, enabling:
- Inspection of resolved aesthetics for any region
- Static SVG export with specific selection/hover states (for thumbnails, documentation, print)

```python
from shinymap import Wash, StillLife, aes, Outline

# Create builder via wash
wc = Wash(shape=aes.ByState(
    base=aes.Shape(fill_color="#e2e8f0"),
    select=aes.Shape(fill_color="#3b82f6"),
))
outline = Outline.from_json("map.json")
builder = wc.build(outline, value={"region_a": 1, "region_b": 0})

# Create snapshot for analysis
pic = StillLife(builder)
pic.aes("region_a")["fill_color"]  # '#3b82f6' (selected)
pic.aes("region_b")["fill_color"]  # '#e2e8f0' (not selected)
pic.aes_table()                     # All regions' aesthetics

# Export static SVG
pic.to_svg()                        # Returns SVG string
pic.to_svg(output="map.svg")        # Writes to file
pic.to_svg(fit=True)                # width/height 100%: fills its container

# With hover state
pic_hovered = StillLife(builder, hovered="region_a")
pic_hovered.to_svg(output="map_hover.svg")
```

`StillLife` also takes `Map(...)`, the builder `@render_map` returns. With
`map_id="result"` it uses that `output_map()`'s outline, mode, wash and `aes`, and
resolves the map through the same functions as `@render_map`
(`uicore/_render_map.py`: `_resolve_map_geometry` for the outline, layers and viewBox,
`_resolve_map_aes` for the look), so the picture matches the browser. Geometry rules:
the outline given to `Map()` wins over `output_map()`'s; layers merge key by key
(outline's own, then `output_map(layers=)`, then `Map(layers=)`); the viewBox is
`Map()`'s, else `output_map()`'s, else the outline's. `map_id` reads the settings
`@render_map` would use (see "Where `output_map()`'s settings live"): in a session, that
session's; outside a session, the latest page-scope entry for the ID.
Without `map_id` it uses `wash=` or `default_wash`, and `Map()` must carry the
outline. `map_id` and `wash` are exclusive, and neither applies to a
`Wash.build()` builder, which is already resolved.

`StillLife(result)` takes the `@render_map` (or `@wc.render_map`) function itself
(spec 008 US4): it calls the function and draws the returned `Map` (a `Wash.build()`
result included, as the output draws it) with the settings `@render_map` reads for that output (`settings_for(<resolved ID>) or {}`, as in
`_MapRenderer.transform()`). The ID is resolved in the module where the function was
defined (the renderer keeps that namespace), so a module's `result` passed from
outside the module still draws that module's map. The function runs in the caller's
reactive context, once per picture; `req()`'s silent exception passes through. With
`map_id=` or `wash=` → `ValueError`; an `async def` function, or one that returns
anything but a `Map`, → `TypeError`.

`build(..., mode=...)` takes the mode the picture represents. With indexed aesthetics
(`mode.aes` is one `aes.Indexed` or an `aes.ByGroup` of them), `StillLife` follows the JS
components: Cycle uses `count % n`, other modes clamp to the last entry; looks apply as
base → indexed value → hover; and no region gets the select look or a selection copy.
`to_svg()` draws the layers in the JS order (see Render order).

**Note**: `StillLife.to_svg()` applies shinymap's resolved aesthetics (selection, hover states). For SVG round-tripping that preserves original aesthetics, use `export_svg()` from `shinymap.outline` instead.

**Swatches** (#143): `Wash.swatches(mode="multiple", *, aes=...)`, and `shinymap.swatches`
for `default_wash`, draw one sample per kind of region (shape, line, text) per state, from
the same `mode=` and `aes=` a map takes. Rows: under a heading per kind, a hovered row
(the samples carry a mouse pointer, drawn by `Swatches`, not by the map) above one without. Columns: the values the mode can take (Single/Multiple: not selected,
selected; Cycle(n): 0 … n−1; Count: 0 … k−1 and "≥ k", where k is `max_count` or the
last `Indexed` entry (1 without one), as every higher count looks the same (`max_count`
caps the look, not the count, so clicks go on past m and the last column reads "≥ m"); Display: each
`Indexed` index, or 0 and 1 without `Indexed`). These are the values a legend shows for
the mode: both come from one function in `shinymap.mode`. Each cell is a `StillLife` of a one-region outline, so it matches the
browser. Returns `Swatches` (`to_svg()`, `_repr_svg_`). Not in it: where each value comes
from, and rows for groups or regions with their own rules.

### Partial Update API

**`update_map(id, *, outline=None, aes=None, fill_color=None, value=None, tooltips=None, session=None)`**
changes an `input_map` from the server, following Shiny's `update_*()` pattern (like
`ui.update_select`). Only the arguments given are sent. An `output_map` changes by
returning a new `Map` from its `@render_map` (redrawn in place since #245), so
`update_map` is for input maps (#155).

It changes what Shiny's `update_*()` changes, and nothing else: the label, the choices and
the value. An `input_map`'s outline and look together say what each region is, as an
input's label and choices do: `outline=`, `aes=`, `fill_color=` and `tooltips=` play the
part of `label=` and `choices=`, `value=` the part of `selected=`. The mode is the kind
of input and is not updated, as `multiple=` is not in `ui.update_select()`. `tooltips=` on
an `output_map` is the one exception, kept for compatibility.

**Updates** (any combination):
- `outline=` gives the map new regions. It stays for the session until the next
  `outline=` or until the map is rebuilt, so later updates name the new regions. The
  map takes the new outline's viewBox and layers (`input_map(view_box=, layers=)` were
  for the old one) and lays out its legend again.
- `aes=` and `fill_color=` set the look. `fill_color=` gives a color per region, as
  `Map(fill_color=)` does, layered over `aes=`.
- `tooltips=` replaces the region tooltips. With `outline=` and without `tooltips=`, the
  map shows `input_map(tooltips=)`.
- `value=` sets the selection, in the form `input_map(value=)` takes (a count per
  region); `{}` clears it. Without `value=` the user's selection stays, except with
  `outline=`: then it is the mode's initial selection (its `selected=` / `values=` that
  the new outline has), because the user's selection named the old regions. A region ID
  that is in both outlines names a different place, so it is not carried over.

**How the map is drawn**: `input_map()` records its outline, mode, wash, aes, tooltips and
legend in the #71 registry (session or page scope, as `output_map()` does); `outline=`
is recorded over them for the session. An update with `outline=`, `aes=` or
`fill_color=` is layered over `input_map(aes=)` (as `Map(aes=)` is over
`output_map(aes=)`), resolved through the map's wash in Python, laid out with the legend
again, and sent as the full `aes` payload (with the regions, viewBox and layers when the
outline changes). Each update replaces the look of the previous one; updates do not pile
up, so the look depends only on `input_map()`, the current outline and the latest
update. An update with none of the three keeps the current look.

**Names never stop the app**: an update meets a pair of outline and look only when a user
picks it, so names that the map does not have warn, as `Map()` does, and the map ignores
them. With `outline=`, what `input_map()` named (its aes, tooltips, the mode's
`selected=` and `aes=`) is checked against the new outline too. To try every pair ahead,
`Outline.check(aes=, fill_color=, tooltips=, value=, mode=)` raises the same errors
`input_map()` raises at startup; an app calls it in a test or at startup.

**When it is sent**: after the session's outputs of the same cycle, as an output value
is. The update is drawn then, from the settings recorded by then, so it reaches a map
that `@render.ui` rebuilds in the same cycle, and the server and the page agree on the
outline. `outline=` is recorded only once its update is drawn and sent; an update that
fails leaves the map as it was. React may batch two renders into one, so a `value=` the
map has not applied yet goes with the next render too.

**Errors**: `outline=`, `aes=` or `fill_color=` for an `output_map` raises `ValueError`
pointing to `Map()` from `@render_map`, and an `aes=` that is not an aes object raises
`TypeError`, both at the call: these are programming errors that the first call shows.
Before any `input_map` with the ID is recorded (an effect that runs before the map's
`@render.ui`), the three warn and are ignored; `value=` and `tooltips=` are sent as
given. `value=` and `tooltips=` alone never need the recorded settings: if the page's
settings are no longer on the server, they are sent unchecked.

**Bookmarks**: the page key input of every map is typed (`shinymap.pageKey`); its input
handler adds it to the session's bookmark exclusions as it arrives, so a map whose
settings are never read keeps its key out of the URL too.

**Example** (`examples/app_update_map.py`):
```python
@reactive.effect
def _repaint():
    update_map("hues", fill_color=palette(input.tone()))  # the picks stay

@reactive.effect
@reactive.event(input.clear)
def _clear():
    update_map("hues", value={})  # clear the selection
```

### SVG Rendering and Layered Overlays

**Challenge**: SVG elements render in DOM order (painter's algorithm). Later elements appear on top, causing border visibility issues:
- SVG strokes are centered on paths (50% inside, 50% outside)
- Adjacent regions' fills can hide neighboring regions' strokes
- Transparent strokes are invisible (adjacent fills show through)
- Selected/hovered regions' borders get partially hidden by non-selected neighbors

**Solution**: Layered overlay rendering ensures important elements (selected, hovered) are always visible.

**Rendering order** (bottom to top):
1. **Base regions**: All regions with normal aesthetics and click handlers
2. **Overlay geometry**: Non-interactive annotations (dividers, borders, grids) with `pointer-events: none`
3. **Selection overlay**: Duplicates of selected/active regions with selection aesthetics and `pointer-events: none`
4. **Hover overlay**: Duplicate of hovered region with hover aesthetics and `pointer-events: none`

This multi-layer approach guarantees:
- Selected regions' borders are fully visible on top of non-selected regions
- Hovered regions' borders are fully visible on top of everything
- All overlays use `pointer-events: none` so clicks pass through to base regions
- No z-index conflicts or CSS hacks needed

Within each layer, regions are drawn in the outline's order, in the browser and in
`StillLife` alike, so placing a region later in the outline puts it on top. JS objects
list integer-like keys ("2", "10") first, so the payload carries `region_order`, the
outline's region IDs as a list, and the JS components draw in that order (#115).

**Example with hover highlighting** (v0.2.0 syntax):

```python
from shinymap import input_map, aes

# Input map with custom aesthetics
input_map(
    "prefecture_selector",
    GEOMETRY,
    tooltips=TOOLTIPS,
    mode="single",
    aes=aes.ByState(
        base=aes.Shape(fill_color="#e5e7eb", stroke_color="#d1d5db", stroke_width=1),
        hover=aes.Shape(stroke_color="#374151", stroke_width=2),
        select=aes.Shape(fill_color="#3b82f6"),
    ),
)
```

The hover overlay is automatically rendered on top of everything, ensuring the darker, thicker border is always fully visible even when adjacent regions would normally hide parts of it.

**Non-Interactive Annotation Layers**

**Purpose**: Display static annotation layers that render above base regions but below selection/hover highlights.

**Use cases**:
- Dividing lines (e.g., separating repositioned insets from mainland)
- Administrative boundaries that aren't clickable regions
- Grid lines or reference markers

**Current implementation** (v0.2.0 - layers parameter):

```python
from shinymap import input_map, aes
from shinymap.outline import Outline

# Option 1: Use path_as_line() for line regions
outline = Outline.from_json("map.json").path_as_line("_dividers")
input_map("map_id", outline, mode="single")

# Option 2: Use aes.ByGroup for per-region styling
input_map(
    "map_id",
    outline,
    mode="single",
    aes=aes.ByGroup(
        __all=aes.Shape(fill_color="#e2e8f0"),
        _dividers=aes.Line(stroke_color="#999", stroke_width=2),
    ),
)
```

**Implementation details**:
- Overlay layer rendered AFTER interactive regions, BEFORE selection/hover
- `pointerEvents="none"` prevents click interference

**Layer System** (v0.2.0):

Regions can be assigned to non-interactive layers via Outline methods or the `layers` parameter:

```python
from shinymap import input_map, aes
from shinymap.outline import Outline

# Method 1: Use set_overlays() on Outline
outline = Outline.from_json("map.json").set_overlays(["_border", "_dividers"])

# Method 2: Use merge_layers() for multiple layer types
outline = outline.merge_layers({
    "underlay": ["_grid"],
    "overlay": ["_border"],
})

# Method 3: move_layer() for a fluent API
outline = (
    Outline.from_json("map.json")
    .move_layer("underlay", "_grid", "_background")
    .move_layer("overlay", "_border", "_dividers")
    .move_layer("hidden", "_construction_guides")
)

# Method 4: Specify layers explicitly via input_map/output_map parameter
input_map(
    "map_id",
    outline,
    layers={
        "underlay": ["grid_lines"],
        "overlay": ["border_lines"],
        "hidden": ["construction_guides"],
    },
)
```

Layer keys are singular: `underlay`, `overlay`, `annotation`, `hidden`. The pre-0.3
plural keys (`underlays`, `overlays`, `annotations`) raise `ValueError` naming the
singular key, wherever they appear: the outline's `_metadata`, `merge_layers()`,
`layers=` on `Map()`. Silently ignoring them turned overlays into clickable regions.

**Line regions** (v0.2.0):

Mark path regions that represent lines (not filled shapes) for automatic stroke-only rendering:

```python
# Mark regions containing lines described in path notation
outline = outline.path_as_line("_divider_lines", "_grid")

# These regions automatically get stroke-only aesthetics
# (fill="none", stroke applied from default line aesthetic)
```

**Render order** (6 layers, bottom to top; the same in JS and `StillLife.to_svg()`):
1. **Underlay** - Background elements (grids, reference lines)
2. **Base regions** - Interactive regions with click/hover handling
3. **Overlay** - Non-interactive annotations (borders, dividers)
4. **Selection overlay** - Selected base regions (border visibility); skipped with indexed aesthetics
5. **Hover overlay** - Hovered region
6. **Annotation** - Non-interactive, always on top, even above hover (labels)

**Type-safe Aesthetic Builders**:

```python
from shinymap import aes

# IDE autocomplete for all aesthetic properties
grid_style = aes.Line(
    stroke_color="#ddd",
    stroke_width=1,
    stroke_dasharray=aes.line.dashed,  # Predefined: solid, dashed, dotted, dash_dot
)

shape_style = aes.Shape(
    fill_color="#3b82f6",
    fill_opacity=0.8,
    stroke_color="#1e40af",
    stroke_width=2,
)

text_style = aes.Text(
    fill_color="#000",
    stroke_color="#fff",  # Outline for readability
    stroke_width=0.5,
)
```

**Example** (Japan prefecture map with grid underlay and dividers overlay):

```python
@render_map
def prefecture_map():
    return Map().with_value({pid: 1 for pid in input.selected_prefectures()})

# Static layer configuration in output_map (v0.2.0)
output_map(
    "prefecture_map",
    GEOMETRY,
    layers={"underlay": ["grid"], "overlay": ["dividers"]},
    aes=aes.ByGroup(
        grid=aes.Line(stroke_color="#eee", stroke_dasharray="5,5"),
        dividers=aes.Line(stroke_color="#999", stroke_width=2),
    ),
)
```

### Static vs Dynamic Parameters

Separate structural configuration (static) from reactive data (dynamic) to keep server code clean and focused.

**Current API** (v0.2.0+):

```python
from shinymap import output_map, render_map, Map, aes

# UI layer - define static structure once
app_ui = ui.page_fluid(
    output_map(
        "my_map",
        OUTLINE,                     # Static - defined once
        tooltips=TOOLTIPS,           # Static - defined once
        aes=aes.ByState(...),        # Static - defined once
        layers={"overlay": [...]},   # Static - defined once
    ),
)

# Server layer - focus only on reactive data transformations
@render_map
def my_map():
    # Just provide dynamic value - static config already in output_map()
    return Map().with_value(counts)
```

**Benefits**:
1. **Cleaner server code**: No repeated outline/tooltips/viewBox in every render function
2. **Better separation of concerns**: UI layer = structure, server layer = data transformations
3. **Easier maintenance**: Static configuration in one place, visible in UI definition
4. **Consistent with Shiny patterns**: Similar to how `output_plot(width=, height=)` defines figure size in UI, not in render function

Static parameters defined in `output_map()` are merged with dynamic parameters from `Map()` builders.

**Where `output_map()`'s settings live** (#71; `uicore/_registry.py`): a scoped
registry, so no session reads another's settings (before 0.5.0 one process-wide dict
keyed by output ID leaked settings between sessions of one worker).
- Session scope: `output_map()` runs under a real session (`@render.ui`, Express's
  per-session run). Stored per (root session, resolved ID) in a `reactive.value`, so
  rebuilding `output_map()` redraws the map; freed in `on_ended`.
- Page scope: no session or a stub session (static Core UI, `app_ui(request)`, Express's
  startup run). Stored per (resolved ID, key), key = SHA-256 of the resolved
  ID and the settings as JSON, objects as [type, state] (same key in every worker
  process and across restarts). Dict order is kept, because it can change the drawing
  (`ByGroup` order decides overlaps, region order is paint order); sets are sorted. The key is
  embedded in the container and sent back by an input binding as the hidden input
  `.shinymap_key_<resolved ID>`, part of Shiny's `init` message; excluded from
  bookmarks. LRU-capped per ID (`PAGE_ENTRIES_PER_ID`).
- `settings_for(id)`: the session's own entry, else the page entry named by the key
  (an unset key waits silently; an unknown one, evicted or from another worker, is an
  error asking for a reload), copied into the session on first read. With no session,
  the latest page entry.
- Without an `output_map()` (an ID never recorded), `@render_map` draws with the default
  settings (`Display()`, no `aes`) rather than waiting; it neither fails nor reads another
  session's settings. User docs only say that `@render_map` fills an `output_map()`
  (maintainer decision, 2026-12-17).
- Remaining limit: an `app_ui(request)` whose settings vary needs the page's GET and
  websocket on the same worker (sticky sessions, which Shiny requires anyway).

**Layering `Map()` over `output_map()`**: `output_map()` records its unresolved `aes` and
its wash. `@render_map` layers `Map(aes=...)` over that aes, state by state, then resolves
the result through the wash once:
- `base`, `select` and `hover` each inherit field by field: a field the upper layer
  leaves out keeps the lower one's (a `PARENT` expression is kept as written, and is
  resolved against the region's base when drawn)
- an unset field keeps the lower value; `None` turns the state off

`Map(fill_color={region_id: color})` and `MapBuilder.with_fill_color()` color regions
by value, e.g. with a color scale's output. Each entry becomes
`aes.Shape(fill_color=...)` for that region, layered over `aes=` the same way, so the
region's other properties are kept:

```python
@render_map
def my_map():
    return Map(fill_color=scale_continuous(rates, region_ids, vmin=0, vmax=100))
```

**Unknown names** (#169): the app passes names that match the map; trimming data to
the map is the app's job. What happens to a name the map does not have depends on when
the name is fixed:
- Fixed at startup, in `input_map()` / `output_map()`: `tooltips=`, `value=`, `layers=`
  (keys and members), `Single/Multiple(selected=)`, and the keys of an `aes.ByGroup` in
  `aes=` or the mode's `aes=`. An unknown name raises `ValueError` naming the map, the
  argument and the names (at most 5, then "and N more"). `output_map(id)` given no
  outline checks these when `@render_map` (or `StillLife(map_id=)`) first draws the map
  with an outline, and raises there, still naming `output_map("id")`.
- Arriving with each draw, in `Map()` (drawn by `@render_map` or `StillLife`) and in
  a wash's `build()`: the same arguments plus `fill_color=` only warn (`UserWarning`,
  labeled `@render_map "id"`, `StillLife` or `Wash.build`), and the
  map ignores those names and still draws, so new data (an upload, a refresh) never turns
  the user's map into an error. The warning shows how to trim:
  `{k: v for k, v in data.items() if k in outline.regions}`.

Valid names: region IDs are all of `outline.regions` (overlay regions included); layer
members and `aes.ByGroup` keys may also be group names; `aes.ByGroup` keys may also be
`__all`, `__shape`, `__line`, `__text`; layer keys are `underlay`, `overlay`,
`annotation`, `hidden` (the plural keys keep their own error). `update_map()` checks
names against an `input_map`'s current outline and warns, as `Map()` does;
`Outline.check()` raises, as `input_map()` does (#155).

## Shiny for R (Future Work)

- Mirror the Python API and packaging approach (bundle assets in `inst/www`, provide `input_map`, `output_map`, etc.).
- Align documentation, naming, and behavior so users can switch between Python and R with minimal friction.

## Testing & CI

- Frontend: unit/snapshot tests for map rendering and interaction logic.
- Python: integration tests ensuring the adapters produce correct payloads and hide frontend concerns.
- Plan future R tests once the adapter exists.
- Enforce lint/format (TypeScript + ESLint, Python linting) via CI (e.g., GitHub Actions).

## Documentation

- README / docs should cover:
  - React usage (import map primitives, pass geometry + fill data).
  - Python quickstart with full code sample (showing cycle/maxSelection + resolveAesthetic usage).
  - Schema for geometry/paths and how to regenerate them.
  - Versioning policy and changelog location.
  - Future R package expectations.
- Keep prose concise and human-friendly; highlight default behaviors (e.g., tooltips static, hover visual-only).

## Performance Considerations

**Input components**: Highly efficient. Click interactions update only the specific regions that changed via React's reconciliation. No performance concerns for typical use cases (dozens to hundreds of regions).

**Output components**: When input data changes, `@render_map` re-executes, serializes the complete map state to JSON, and sends it to the client. `render_map` is a `shiny.render.renderer.Renderer` (as `render.data_frame` is), and its JS output binding renders each value into the React root already on the `output_map` element, so React reconciliation updates only the changed DOM elements; the SVG is not rebuilt (#245). `update_map(tooltips=)` on an output map re-renders the same root. `@render_map` accepts only a `Map`; other UI goes through `@render.ui`.

**Known limitation**: Output maps don't leverage Shiny's fine-grained reactivity at the region level. All regions are treated as a single reactive dependency. This is a **general Shiny pattern** (similar to matplotlib plot regeneration) rather than shinymap-specific.

**When this matters**:
- Maps with >500 regions
- Computationally expensive color scaling
- High interaction frequency

**Mitigation strategies**:
- React handles DOM reconciliation efficiently; typical maps (<100 regions) update smoothly
- JSON payloads are small (<50KB for typical geographic maps)
- For expensive computations: use standard Shiny patterns (action buttons, debouncing, caching)
- Example: Defer rendering until user clicks "Update Map" button

**Future optimization**: Implement delta-based updates to send only changed regions. This requires custom Shiny bindings and increases implementation complexity. Defer until real-world use cases demonstrate need.

## Accessibility

**Goal**: These are input components, not just pictures. Proper accessibility would be a genuine differentiator.

**Current status**: Basic mouse interaction implemented (hover, click).

**Planned features** (with limitations):
- **Keyboard navigation**: Tab/Shift+Tab to move between regions, Enter/Space to select/toggle. Feasible for small to medium maps (<100 regions).
- **ARIA labels**: `aria-label` for each region, basic screen reader support. Straightforward to implement.
- **ARIA roles**: Explore appropriate roles for radio/checkbox group semantics. May be challenging to map visual spatial layouts to traditional form control roles.
- **Focus indicators**: Visual feedback for keyboard focus distinct from mouse hover. Straightforward.

**Challenges**:
- Complex ARIA role semantics for non-standard spatial layouts
- Focus management with hundreds/thousands of regions
- Screen reader verbosity with many regions

Accessibility is planned with specific limitations acknowledged. Not all features from standard form controls will translate cleanly to spatial visual interfaces.

## Interactive Output Maps

Output maps can optionally respond to click events using `Display(clickable=True)` mode:

```python
from shinymap import output_map, render_map, Map
from shinymap.mode import Display

# UI - output map with click events enabled
output_map(
    "my_map",
    OUTLINE,
    mode=Display(clickable=True, input_id="clicked_region"),
)

@render_map
def my_map():
    return Map().with_value(status_values)

# Server - handle click events
@reactive.effect
@reactive.event(input.clicked_region)
def handle_click():
    region_id = input.clicked_region()
    # Handle the click (e.g., show details, copy to clipboard)
```

**Display mode options**:
- `Display()`: Hover only, no click (default)
- `Display(clickable=True)`: Emit click events to default input ID (output ID + "_click")
- `Display(clickable=True, input_id="custom")`: Emit click events to custom input ID
- `Display(aes=aes.Indexed(...))`: Value-indexed aesthetics for choropleth-style visualizations

### Alternative: `@render.ui` with `input_map`

For cases requiring fully dynamic UI (e.g., changing geometry, tooltips, or mode based on reactive inputs), the idiomatic Shiny pattern is `@render.ui`:

```python
# UI
ui.output_ui("color_ring_ui")

# Server
@render.ui
def color_ring_ui():
    tone = input.tone_selector()
    colors = get_pccs_colors(tone)
    color_data = get_color_conversions(colors)

    # Dynamically recreate input_map with updated tooltips
    tooltips = {color_id: format_color_data(color_data[color_id]) for color_id in colors}

    return input_map(
        "selected_color",
        PCCS_OUTLINE,
        tooltips=tooltips,
        mode="single",
    )
```

**When to use each approach**:

| Approach | Use When |
|----------|----------|
| `Display(clickable=True)` | Static structure, dynamic values; click events needed |
| `@render.ui` + `input_map` | Dynamic structure (geometry, tooltips, mode change reactively) |

**Performance comparison**: Future work. Both approaches use React reconciliation at the component level; benchmarking is needed to quantify differences for typical use cases.

## Open / Deferred Items

- Hover events remain visual only; revisit if live hover data is ever required.
- Optional decorator APIs and additional syntactic sugar are undecided; revisit once core UX is validated.
- Python adapter: add static per-region aesthetic overrides (per-id fills/props) to mirror React flexibility.
