# input_map

``` python
input_map(
    id,
    outline,
    mode,
    *,
    tooltips=None,
    aes=MISSING,
    value=None,
    view_box=None,
    layers=None,
    legend=None,
    raw=False,
    width='100%',
    height='320px',
    class_=None,
    style=None,
)
```

A map whose regions the user clicks to choose, as a Shiny input.

`shinymap.input_map` exports this method, bound to `default_wash`; a `Wash` you make has the same method with its own look.

`input.<id>()` depends on the mode:

- `"single"` / `Single()`: the selected region ID (`str`), or `None` when nothing is selected, as before the first click.
- `"multiple"` / `Multiple()`: a `tuple[str, ...]` of selected region IDs, `()` before the first click, like `ui.input_checkbox_group`. The order is not meaningful; sort it if it matters.
- `Cycle()` / `Count()`: a `dict[str, int]` from region ID to its count.

With `raw=True` every mode gives the `dict[str, int]`.

The map fills a box of `width` by `height` (`"100%"` by `"320px"` by default) and keeps the outline’s aspect ratio, centered in the box, so the height is enough to size it.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | Input ID for Shiny | *required* |
| outline | Outline | Outline object | *required* |
| mode | Literal\['single', 'multiple'\] \| ModeType | Interaction mode (“single”, “multiple”, or Mode class instance) | *required* |
| tooltips | dict\[str, str\] \| None | Region tooltips as {region_id: tooltip_text} | `None` |
| aes | AesParam | Aesthetic overrides (ByGroup, ByState, or BaseAesthetic). Merged with Wash defaults. | `MISSING` |
| value | dict\[str, int\] \| None | Initial selection state as {region_id: count}, e.g. `{"r1": 1}` to start with `r1` selected | `None` |
| view_box | tuple\[float, float, float, float\] \| None | Override viewBox tuple | `None` |
| layers | dict\[str, list\[str\]\] \| None | Region or group IDs per layer, e.g. `{"underlay": [...], "overlay": [...], "annotation": [...], "hidden": [...]}` | `None` |
| legend | Legend \| None | A `Legend` drawn beside the map, e.g. `Legend()` for a square per value the mode can take | `None` |
| raw | bool | If True, return raw dict\[str, int\] value instead of transformed types (str for single, tuple for multiple). Useful when you need consistent dict format regardless of mode. | `False` |
| width | str \| None | Container width (CSS) | `'100%'` |
| height | str \| None | Container height (CSS) | `'320px'` |
| class\_ | str \| None | Additional CSS classes | `None` |
| style | MutableMapping\[str, str\] \| None | Additional inline styles | `None` |

## Returns

| Name | Type    | Description                    |
|------|---------|--------------------------------|
|      | TagList | TagList with the map component |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | `tooltips`, `value`, `layers`, the mode’s `selected` or a group in `aes` names a region, group or layer the outline does not have. |

## Examples

``` pycon
>>> from shinymap import Outline, input_map
>>> outline = Outline.from_dict({
...     "a": "M 0 0 L 10 0 L 10 10 Z",
...     "b": "M 0 0 L 0 10 L 10 10 Z",
... })
>>> _ = input_map(
...     "region",
...     outline,
...     mode="multiple",
...     tooltips={"a": "Region A", "b": "Region B"},
...     value={"a": 1},
... )
```

In the server, `input.region()` is `("a",)` until the user clicks.
