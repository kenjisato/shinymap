# Python API Reference

## Core Components

Main UI components for creating interactive maps

|  |  |
|----|----|
| [input_map](../python/input_map.llms.md#shinymap.input_map) | A map whose regions the user clicks to choose, as a Shiny input. |
| [output_map](../python/output_map.llms.md#shinymap.output_map) | The place in the UI where a `render_map` output is drawn. |
| [render_map](../python/render_map.llms.md#shinymap.render_map) | Decorator for the server function that draws an `output_map`. |
| [update_map](../python/update_map.llms.md#shinymap.update_map) | Change an input_map from the server: its regions, its look, its selection. |
| [input_radio_buttons](../python/input_radio_buttons.llms.md#shinymap.input_radio_buttons) | Visual radio buttons using map regions. |
| [input_checkbox_group](../python/input_checkbox_group.llms.md#shinymap.input_checkbox_group) | Visual checkbox group using map regions. |
| [Map](../python/Map.llms.md#shinymap.Map) | Create map from Outline object. |
| [Legend](../python/Legend.llms.md#shinymap.Legend) | A key beside the map: a square for each color, with its label. |
| [types.MapBuilder](../python/types.MapBuilder.llms.md#shinymap.types.MapBuilder) | Fluent builder for constructing map payloads with method chaining. |
| [Outline](../python/Outline.llms.md#shinymap.Outline) | Canonical outline representation with polymorphic elements. |
| [Wash](../python/Wash.llms.md#shinymap.Wash) | Create configured map functions with custom default aesthetics. |
| [default_wash](../python/default_wash.llms.md#shinymap.default_wash) | Functions configured by Wash(). |
| [default_wash.glaze](../python/default_wash.glaze.llms.md#shinymap.default_wash.glaze) | Make a new wash from this one, changing only what you pass. |
| [default_wash.build](../python/default_wash.build.llms.md#shinymap.default_wash.build) | Create a MapBuilder with wash aesthetics applied. |

## Selection Modes

Mode classes controlling selection behavior

|  |  |
|----|----|
| [mode.Single](../python/mode.Single.llms.md#shinymap.mode.Single) | Single selection mode with customization options. |
| [mode.Multiple](../python/mode.Multiple.llms.md#shinymap.mode.Multiple) | Multiple selection mode with customization options. |
| [mode.Cycle](../python/mode.Cycle.llms.md#shinymap.mode.Cycle) | Cycle mode - finite state cycling (e.g., a four-level rating). |
| [mode.Count](../python/mode.Count.llms.md#shinymap.mode.Count) | Count mode - unbounded counting. |
| [mode.Display](../python/mode.Display.llms.md#shinymap.mode.Display) | Display-only mode for output_map. |

## Aesthetics

Classes for styling map regions

|  |  |
|----|----|
| [aes.Shape](../python/aes.Shape.llms.md#shinymap.aes.Shape) | Create shape aesthetic (fill and stroke). |
| [aes.Line](../python/aes.Line.llms.md#shinymap.aes.Line) | Create line aesthetic (stroke only, no fill). |
| [aes.Text](../python/aes.Text.llms.md#shinymap.aes.Text) | Create text aesthetic (fill for color, stroke for outline). |
| [aes.Path](../python/aes.Path.llms.md#shinymap.aes.Path) | Create path aesthetic (flexible: can be filled or stroke-only). |
| [aes.ByState](../python/aes.ByState.llms.md#shinymap.aes.ByState) | Container for element aesthetics across interaction states. |
| [aes.ByGroup](../python/aes.ByGroup.llms.md#shinymap.aes.ByGroup) | Container for aesthetics by group/region name. |
| [aes.Indexed](../python/aes.Indexed.llms.md#shinymap.aes.Indexed) | Create indexed aesthetic for multi-state modes (Cycle, Count). |

## Color Scales

Functions for generating fill colors

|  |  |
|----|----|
| [aes.color.scale_sequential](../python/aes.color.scale_sequential.llms.md#shinymap.aes.color.scale_sequential) | Color counts (clicks, tallies) along a sequential palette. |
| [aes.color.scale_continuous](../python/aes.color.scale_continuous.llms.md#shinymap.aes.color.scale_continuous) | Color data values (populations, ratios, …) along a sequential palette. |
| [aes.color.scale_diverging](../python/aes.color.scale_diverging.llms.md#shinymap.aes.color.scale_diverging) | Create a diverging color scale (red-white-blue style). |
| [aes.color.scale_qualitative](../python/aes.color.scale_qualitative.llms.md#shinymap.aes.color.scale_qualitative) | Create a qualitative color scale for categorical data. |

## Color Palettes

Lists of colors for scales and aes.Indexed, following Color Universal Design (CUD)

|  |  |
|----|----|
| [aes.color.QUALITATIVE](../python/aes.color.QUALITATIVE.llms.md#shinymap.aes.color.QUALITATIVE) | Seven hues for categories (Okabe–Ito without black). Default of `scale_qualitative`. |
| [aes.color.SEQUENTIAL_BLUE](../python/aes.color.SEQUENTIAL_BLUE.llms.md#shinymap.aes.color.SEQUENTIAL_BLUE) | Seven blues, light to dark. Default of `scale_sequential` and `scale_continuous`. |
| [aes.color.SEQUENTIAL_GREEN](../python/aes.color.SEQUENTIAL_GREEN.llms.md#shinymap.aes.color.SEQUENTIAL_GREEN) | Seven greens, light to dark. |
| [aes.color.SEQUENTIAL_ORANGE](../python/aes.color.SEQUENTIAL_ORANGE.llms.md#shinymap.aes.color.SEQUENTIAL_ORANGE) | Seven oranges, light to dark. |
| [aes.color.BINARY_TOGGLE](../python/aes.color.BINARY_TOGGLE.llms.md#shinymap.aes.color.BINARY_TOGGLE) | Off and on: light gray, then blue. |
| [aes.color.BINARY_GREEN](../python/aes.color.BINARY_GREEN.llms.md#shinymap.aes.color.BINARY_GREEN) | Off and on: light gray, then green. |
| [aes.color.BINARY_RED](../python/aes.color.BINARY_RED.llms.md#shinymap.aes.color.BINARY_RED) | Off and on: light gray, then red. |
| [aes.color.HUE_CYCLE_4](../python/aes.color.HUE_CYCLE_4.llms.md#shinymap.aes.color.HUE_CYCLE_4) | Four states for a rating: unrated (gray), bad (vermillion), okay (yellow), good (blue). |
| [aes.color.SENTIMENT_3](../python/aes.color.SENTIMENT_3.llms.md#shinymap.aes.color.SENTIMENT_3) | Three states: negative (red), neutral (light gray), positive (blue). |
| [aes.color.PRIORITY_5](../python/aes.color.PRIORITY_5.llms.md#shinymap.aes.color.PRIORITY_5) | Five states, darker with priority: none (gray), then light orange to dark red. |
| [aes.color.LIKERT_5](../python/aes.color.LIKERT_5.llms.md#shinymap.aes.color.LIKERT_5) | Five agreement levels: red, pink, light gray, light blue, blue. |
| [aes.color.NEUTRALS](../python/aes.color.NEUTRALS.llms.md#shinymap.aes.color.NEUTRALS) | Default stroke, active stroke and fill: dark slate and light slate gray. |

## Relative Expressions

PARENT proxy for relative aesthetic values

|  |  |
|----|----|
| [PARENT](../python/PARENT.llms.md#shinymap.PARENT) |  |
| [RelativeExpr](../python/RelativeExpr.llms.md#shinymap.RelativeExpr) | A deferred expression that references a parent property. |
| [resolve_region](../python/resolve_region.llms.md#shinymap.resolve_region) | Resolve the final aesthetic for a region given its state. |
| [preview_region](../python/preview_region.llms.md#shinymap.preview_region) | Preview the aesthetic resolution for a region with verbose output. |
| [RegionState](../python/RegionState.llms.md#shinymap.RegionState) | Represents the state of a region for aesthetic resolution. |
| [AestheticConfig](../python/AestheticConfig.llms.md#shinymap.AestheticConfig) | Configuration for aesthetic resolution. |

## Outline Utilities

Tools for working with SVG outlines

|  |  |
|----|----|
| [outline.Regions](../python/outline.Regions.llms.md#shinymap.outline.Regions) | Dictionary subclass with clean repr for region data. |
| [outline.export_svg](../python/outline.export_svg.llms.md#shinymap.outline.export_svg) | Export shinymap outline to SVG file. |
| [outline.load_sample](../python/outline.load_sample.llms.md#shinymap.outline.load_sample) | Load one of the sample maps bundled with shinymap. |

## shinymapjp

Japan prefecture and municipality maps (separate package: pip install shinymapjp)

|  |  |
|----|----|
| [tile_grid](../python/tile_grid.llms.md#shinymapjp.tile_grid) | Japan’s 47 prefectures as a tile grid: one equal cell per prefecture. |
| [prefectures](../python/prefectures.llms.md#shinymapjp.prefectures) | Japan’s prefectures at their true shapes. |
| [municipalities](../python/municipalities.llms.md#shinymapjp.municipalities) | The municipalities (市区町村) of one prefecture, or of several, as one map. |

## SVG Elements

Element classes that make up an outline

|  |  |
|----|----|
| [svg.Circle](../python/svg.Circle.llms.md#shinymap.svg.Circle) | Circle element with bounds calculation and JSON serialization. |
| [svg.Ellipse](../python/svg.Ellipse.llms.md#shinymap.svg.Ellipse) | Ellipse element with bounds calculation and JSON serialization. |
| [svg.Line](../python/svg.Line.llms.md#shinymap.svg.Line) | Line element with bounds calculation and JSON serialization. |
| [svg.Path](../python/svg.Path.llms.md#shinymap.svg.Path) | Path element with bounds calculation and JSON serialization. |
| [svg.Polygon](../python/svg.Polygon.llms.md#shinymap.svg.Polygon) | Polygon element with bounds calculation and JSON serialization. |
| [svg.Rect](../python/svg.Rect.llms.md#shinymap.svg.Rect) | Rectangle element with bounds calculation and JSON serialization. |
| [svg.Text](../python/svg.Text.llms.md#shinymap.svg.Text) | Text element with bounds calculation and JSON serialization. |
| [svg.is_stroke_only_candidate](../python/svg.is_stroke_only_candidate.llms.md#shinymap.svg.is_stroke_only_candidate) | Detect if elements are likely intended as lines rather than filled shapes. |

## Static Analysis and Export

Inspect resolved aesthetics and export static SVG without a Shiny session

|  |  |
|----|----|
| [StillLife](../python/StillLife.llms.md#shinymap.StillLife) | Static snapshot of a map for aesthetic analysis and SVG export. |
| [swatches](../python/swatches.llms.md#shinymap.swatches) | Check the look of a map before you use it. |

## Kit: Preparing SVG Files

Programmatic counterparts of the sketch app (python -m shinymap.kit.sketch)

|  |  |
|----|----|
| [kit.convert](../python/kit.convert.llms.md#shinymap.kit.convert) | Convert SVG or JSON file to shinymap JSON format. |
| [kit.apply_mapping](../python/kit.apply_mapping.llms.md#shinymap.kit.apply_mapping) | Apply a mapping dict to convert an outline. |
| [kit.generate_code](../python/kit.generate_code.llms.md#shinymap.kit.generate_code) | Generate Python code for the conversion. |
| [kit.describe](../python/kit.describe.llms.md#shinymap.kit.describe) | Generate Text elements with region IDs at each region’s center. |
| [kit.trace](../python/kit.trace.llms.md#shinymap.kit.trace) | Add regions as overlay (default) or underlay to an existing outline. |
