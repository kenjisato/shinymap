# aes.color.scale_diverging

``` python
aes.color.scale_diverging(
    values,
    region_ids,
    low_color='#ef4444',
    mid_color='#f3f4f6',
    high_color='#3b82f6',
    midpoint=0.0,
)
```

Create a diverging color scale (red-white-blue style).

Regions without a value (missing, `None` or NaN) get the same “no data” color as `scale_continuous` (`NEUTRALS["fill"]`), not `mid_color`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| values | Mapping\[str, float \| None\] | Mapping of region_id to numeric value | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| low_color | str | Color for low values | `'#ef4444'` |
| mid_color | str | Color for midpoint value | `'#f3f4f6'` |
| high_color | str | Color for high values | `'#3b82f6'` |
| midpoint | float | Value that maps to mid_color | `0.0` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, str\] | A dict of region ID to hex color that also remembers its scale: pass it |
|  | dict\[str, str\] | as it is to `Map(fill_color=)` and `Legend()` shows the scale. A dict |
|  | dict\[str, str\] | made from it (`dict(...)`, `\|`, a comprehension) loses the scale. |

## Examples

``` pycon
>>> from shinymap.aes.color import scale_diverging
>>> scale_diverging({"a": -1, "b": 0, "c": 2}, ["a", "b", "c"])
{'a': '#ef4444', 'b': '#f3f4f6', 'c': '#3b82f6'}
```
