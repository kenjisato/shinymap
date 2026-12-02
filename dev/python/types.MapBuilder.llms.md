# types.MapBuilder

``` python
types.MapBuilder(
    regions=None,
    *,
    tooltips=None,
    view_box=None,
    _outline=None,
    _resolved_aes=None,
    _mode=None,
)
```

Fluent builder for constructing map payloads with method chaining.

Parameters can be provided here or via output_map(). When both are provided, builder parameters take precedence.

Example (traditional): @render_map def my_map(): return ( Map(outline, tooltips=tooltips, view_box=viewbox) .with_value(my_counts) )

Example (with static params in output_map()): \# UI layer output_map(“my_map”, outline, tooltips=TOOLTIPS, view_box=VIEWBOX)

    # Server layer
    @render_map
    def my_map():
        return Map().with_value(my_counts)

## Methods

| Name | Description |
|----|----|
| [as_json](#shinymap.types.MapBuilder.as_json) | Convert to JSON dict for JavaScript consumption. |
| [with_aes](#shinymap.types.MapBuilder.with_aes) | Set aesthetic configuration. |
| [with_fill_color](#shinymap.types.MapBuilder.with_fill_color) | Color regions by ID, e.g. with the output of `aes.color.scale_sequential`. |
| [with_layers](#shinymap.types.MapBuilder.with_layers) | Set layer configuration. |
| [with_outline_metadata](#shinymap.types.MapBuilder.with_outline_metadata) | Set outline metadata (viewBox, groups). |
| [with_tooltips](#shinymap.types.MapBuilder.with_tooltips) | Set region tooltips. |
| [with_value](#shinymap.types.MapBuilder.with_value) | Set region values (counts, selection state). |
| [with_view_box](#shinymap.types.MapBuilder.with_view_box) | Set the SVG viewBox as tuple (x, y, width, height). |

### as_json

``` python
types.MapBuilder.as_json()
```

Convert to JSON dict for JavaScript consumption.

Returns snake_case keys. JavaScript (shinymap-shiny.js) handles conversion to camelCase.

### with_aes

``` python
types.MapBuilder.with_aes(aes)
```

Set aesthetic configuration.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| aes | AesType | Aesthetic config (ByGroup, ByState, or BaseAesthetic) | *required* |

### with_fill_color

``` python
types.MapBuilder.with_fill_color(fill_color)
```

Color regions by ID, e.g. with the output of `aes.color.scale_sequential`.

Each entry becomes `aes.Shape(fill_color=...)` for that region, layered over any aes already set: other properties of the region are kept.

#### Parameters

| Name       | Type                | Description                    | Default    |
|------------|---------------------|--------------------------------|------------|
| fill_color | Mapping\[str, str\] | Mapping of region ID to color. | *required* |

#### Examples

``` pycon
@render_map
def my_map():
    colors = scale_sequential(counts, region_ids, max_count=5)
    return Map().with_value(counts).with_fill_color(colors)
```

### with_layers

``` python
types.MapBuilder.with_layers(layers)
```

Set layer configuration.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| layers | Mapping\[str, list\[str\] \| None\] | Nested dict with keys ‘underlay’, ‘overlay’, ‘hidden’ | *required* |

### with_outline_metadata

``` python
types.MapBuilder.with_outline_metadata(metadata)
```

Set outline metadata (viewBox, groups).

### with_tooltips

``` python
types.MapBuilder.with_tooltips(tooltips)
```

Set region tooltips.

### with_value

``` python
types.MapBuilder.with_value(value)
```

Set region values (counts, selection state).

Values determine both visual state and selection: - value = 0: not selected (base aesthetic) - value \> 0: selected (select aesthetic applied)

Integer-like values (e.g. numpy ints from pandas) are converted to `int`.

### with_view_box

``` python
types.MapBuilder.with_view_box(view_box)
```

Set the SVG viewBox as tuple (x, y, width, height).
