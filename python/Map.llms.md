# Map

``` python
Map(
    outline=None,
    *,
    view_box=None,
    tooltips=None,
    value=None,
    aes=None,
    fill_color=None,
    layers=None,
    legend=None,
)
```

Create map from Outline object.

When used with output_map() that provides static outline, you can call Map() without arguments. Otherwise, provide an Outline object.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| outline | Outline \| None | Outline object with regions, viewBox, metadata. Optional when used with output_map() | `None` |
| view_box | tuple\[float, float, float, float\] \| None | Override viewBox tuple (for zoom/pan). If None, uses outline.viewbox() | `None` |
| tooltips | dict\[str, str\] \| None | Region tooltips | `None` |
| value | dict\[str, int\] \| None | Region values (counts, selection state). A region with 0 is not selected (base look); one above 0 is selected (select look applied). | `None` |
| aes | AesType | Aesthetic configuration (ByGroup, ByState, or BaseAesthetic). ByState and single aesthetics apply to every region. | `None` |
| fill_color | Mapping\[str, str\] \| None | Mapping of region ID to fill color, e.g. from `aes.color.scale_sequential`. Layered over `aes`. | `None` |
| layers | Mapping\[str, list\[str\] \| None\] \| None | Region or group IDs per layer (keys: underlay, overlay, annotation, hidden) | `None` |
| legend | Legend \| None | A `Legend` drawn beside the map, showing the scale of the `fill_color` colors. Replaces `output_map(legend=...)`. | `None` |

## Returns

| Name | Type       | Description                             |
|------|------------|-----------------------------------------|
|      | MapBuilder | MapBuilder instance for method chaining |

## Examples

``` python
# Standalone usage
geo = Outline.from_dict(data)
Map(geo, value={"a": 1, "b": 1, "c": 0})

# With output_map() providing static outline
output_map("my_map", OUTLINE, tooltips=TOOLTIPS)
@render_map
def my_map():
    return Map().with_value(counts)

# Coloring by value
@render_map
def my_map():
    return Map(fill_color=scale_continuous(rates, region_ids, vmin=0, vmax=100))
```
