# aes.color.scale_qualitative

``` python
aes.color.scale_qualitative(
    categories,
    region_ids,
    palette=QUALITATIVE,
    neutral_color=NEUTRALS['fill'],
)
```

Create a qualitative color scale for categorical data.

Categories are names or numbers (class codes such as 1, 2, 3), not a mix of both. Colors go to the categories in sorted order: names alphabetically, numbers by value. Regions without a category (missing, `None` or NaN) get `neutral_color`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| categories | Mapping\[str, Hashable \| None\] | Mapping of region_id to category name or number (or None) | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| palette | list\[str\] | Color palette to use (cycles if more categories than colors) | `QUALITATIVE` |
| neutral_color | str | Color for regions with no category | `NEUTRALS['fill']` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, str\] | A dict of region ID to hex color that also remembers its scale: pass it |
|  | dict\[str, str\] | as it is to `Map(fill_color=)` and `Legend()` shows the scale. A dict |
|  | dict\[str, str\] | made from it (`dict(...)`, `\|`, a comprehension) loses the scale. |

## Examples

``` pycon
>>> from shinymap.aes.color import scale_qualitative
>>> scale_qualitative({"a": "north", "b": "south", "c": "north"}, ["a", "b", "c"])
{'a': '#e69f00', 'b': '#56b4e9', 'c': '#e69f00'}
```
