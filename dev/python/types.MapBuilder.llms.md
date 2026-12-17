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
| [with_aes](#shinymap.types.MapBuilder.with_aes) | Set aesthetic configuration. |
| [with_fill_color](#shinymap.types.MapBuilder.with_fill_color) | Color regions by ID, e.g. with the output of `aes.color.scale_sequential`. |
| [with_layers](#shinymap.types.MapBuilder.with_layers) | Set layer configuration. |
| [with_legend](#shinymap.types.MapBuilder.with_legend) | Draw a legend beside the map (see `Legend`). |
| [with_tooltips](#shinymap.types.MapBuilder.with_tooltips) | Set region tooltips. |
| [with_value](#shinymap.types.MapBuilder.with_value) | Set region values (counts, selection state). |
| [with_view_box](#shinymap.types.MapBuilder.with_view_box) | Set the SVG viewBox as tuple (x, y, width, height). |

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

Each entry becomes `aes.Shape(fill_color=...)` for that region, layered over any aes already set: other properties of the region are kept. Colors from a `scale_*` function also give `Legend()` its scale.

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
| layers | Mapping\[str, list\[str\] \| None\] | Region or group IDs per layer, with keys ‘underlay’, ‘overlay’, ‘annotation’, ‘hidden’ | *required* |

### with_legend

``` python
types.MapBuilder.with_legend(legend)
```

Draw a legend beside the map (see `Legend`).

Replaces the legend given to `output_map(legend=...)`.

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
