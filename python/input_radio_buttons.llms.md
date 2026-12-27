# input_radio_buttons

``` python
input_radio_buttons(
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

Visual radio buttons using map regions.

Single-selection mode: clicking a region selects it, clicking another deselects the previous one. Returns `str | None` (selected region ID).

This is a sugar function for `input_map(..., mode="single")`. It always uses the default look. For colors (`aes=`) or a key (`legend=`), call `input_map(id, outline, mode="single", ...)` instead; write `selected="a"` there as `value={"a": 1}`. With a wash of your own, call its `input_map` the same way. Layers come from the outline (`Outline.move_layer`), so this function follows them as they are.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | Input ID for Shiny | *required* |
| outline | Outline | Outline object with regions | *required* |
| tooltips | dict\[str, str\] \| None | Region tooltips as {region_id: tooltip_text} | `None` |
| selected | str \| None | Initially selected region ID | `None` |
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
>>> from shinymap import input_radio_buttons
>>> from shinymap.outline import Outline

>>> geo = Outline.from_dict({"r1": "M 0 0 L 10 10"})
>>> _ = input_radio_buttons("region", geo)
```
