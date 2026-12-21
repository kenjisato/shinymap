# aes.color.scale_continuous

``` python
aes.color.scale_continuous(
    values,
    region_ids,
    palette=SEQUENTIAL_BLUE,
    neutral_color=NEUTRALS['fill'],
    vmin=None,
    vmax=None,
)
```

Color data values (populations, ratios, …) along a sequential palette.

For data rather than click counts: values may be floats, the range is set by `vmin` / `vmax` (values outside are clamped), and regions without a value (missing, `None` or NaN) get `neutral_color`, so “no data” stays distinguishable from the lowest value. For counts from a Count input, use `scale_sequential`, which treats a missing region as zero.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| values | Mapping\[str, float \| None\] | Mapping of region_id to a number (int, float, numpy scalars). | *required* |
| region_ids | list\[str\] | All region IDs to include. | *required* |
| palette | list\[str\] | Color palette to use (default: `shinymap.aes.color.SEQUENTIAL_BLUE`). | `SEQUENTIAL_BLUE` |
| neutral_color | str | Color for regions without a value. | `NEUTRALS['fill']` |
| vmin | float \| None | Value mapped to `palette[0]`. Default: the minimum value. | `None` |
| vmax | float \| None | Value mapped to `palette[-1]`. Default: the maximum value. | `None` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, str\] | A dict of region ID to hex color that also remembers its scale: pass it |
|  | dict\[str, str\] | as it is to `Map(fill_color=)` and `Legend()` shows the scale. A dict |
|  | dict\[str, str\] | made from it (`dict(...)`, `\|`, a comprehension) loses the scale. |

## Examples

``` pycon
>>> from shinymap.aes.color import scale_continuous
>>> fills = scale_continuous({"a": 1.5, "b": 4.5}, ["a", "b", "c"])
>>> fills["a"], fills["b"], fills["c"]
('#f9f9f9', '#00366c', '#e2e8f0')
```
