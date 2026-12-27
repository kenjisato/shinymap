# input_checkbox_group

``` python
input_checkbox_group(
    id,
    outline,
    *,
    tooltips=None,
    selected=None,
    view_box=None,
    width='100%',
    height='320px',
    class_=None,
    style=None,
)
```

Visual checkbox group using map regions.

Multiple-selection mode: clicking toggles selection state. Returns `tuple[str, ...]` (the selected region IDs).

This is a sugar function for `input_map(..., mode="multiple")`. It always uses the default look. For colors (`aes=`) or a key (`legend=`), call `input_map(id, outline, mode="multiple", ...)` instead; write `selected=["a", "b"]` there as `value={"a": 1, "b": 1}`. With a wash of your own, call its `input_map` the same way. Layers come from the outline (`Outline.move_layer`), so this function follows them as they are.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | Input ID for Shiny | *required* |
| outline | Outline | Outline object with regions | *required* |
| tooltips | dict\[str, str\] \| None | Region tooltips as {region_id: tooltip_text} | `None` |
| selected | list\[str\] \| None | Initially selected region IDs | `None` |
| view_box | tuple\[float, float, float, float\] \| None | Override viewBox tuple | `None` |
| width | str \| None | Container width (CSS) | `'100%'` |
| height | str \| None | Container height (CSS) | `'320px'` |
| class\_ | str \| None | Additional CSS classes | `None` |
| style | MutableMapping\[str, str\] \| None | Additional inline styles | `None` |

## Returns

| Name | Type    | Description                    |
|------|---------|--------------------------------|
|      | TagList | TagList with the map component |

## Examples

``` pycon
>>> from shinymap import input_checkbox_group
>>> from shinymap.outline import Outline

>>> geo = Outline.from_dict({"a": "M 0 0 L 10 10", "b": "M 10 10 L 20 20"})
>>> _ = input_checkbox_group("regions", geo, selected=["a", "b"])
```
