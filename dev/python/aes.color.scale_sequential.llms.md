# aes.color.scale_sequential

``` python
aes.color.scale_sequential(
    counts,
    region_ids,
    palette=SEQUENTIAL_BLUE,
    max_count=None,
)
```

Color counts (clicks, tallies) along a sequential palette.

Count 0 is `palette[0]` and `max_count` is `palette[-1]`. A region missing from `counts` counts as 0 (as `value_counts()` leaves out zeros), so every region gets a palette color and there is no “no data” color. For data that can be unknown, use `scale_continuous`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| counts | Mapping\[str, int\] | Mapping of region_id to count | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| palette | list\[str\] | Color palette to use (default: `shinymap.aes.color.SEQUENTIAL_BLUE`) | `SEQUENTIAL_BLUE` |
| max_count | int \| None | Fixed maximum for scaling. If None, uses dynamic max from counts. For interactive visualizations, use a fixed value to prevent other regions from changing color when one region is clicked. | `None` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, str\] | A dict of region ID to hex color that also remembers its scale: pass it |
|  | dict\[str, str\] | as it is to `Map(fill_color=)` and `Legend()` shows the scale. A dict |
|  | dict\[str, str\] | made from it (`dict(...)`, `\|`, a comprehension) loses the scale. |

## Examples

``` pycon
>>> from shinymap.aes.color import scale_sequential
>>> fills = scale_sequential({"a": 0, "b": 3}, ["a", "b", "c"], max_count=3)
>>> fills["a"], fills["b"], fills["c"]  # "c" has no count: counted as 0
('#f9f9f9', '#00366c', '#f9f9f9')
```
