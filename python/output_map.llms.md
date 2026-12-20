# output_map

``` python
output_map(
    id,
    outline=None,
    *,
    mode=None,
    aes=MISSING,
    tooltips=None,
    view_box=None,
    layers=None,
    legend=None,
    width='100%',
    height='320px',
    class_=None,
    style=None,
)
```

The place in the UI where a `render_map` output is drawn.

`shinymap.output_map` exports this method, bound to `default_wash`; a `Wash` you make has the same method with its own look. The `@render_map` function with the same name as `id` fills it with a `Map`. Give the outline here or in `Map(outline)`.

The map fills a box of `width` by `height` (`"100%"` by `"320px"` by default) and keeps the outline’s aspect ratio, centered in the box.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | Output ID (must match @render_map function name) | *required* |
| outline | Outline \| None | Outline object | `None` |
| mode | Display \| None | Display mode with optional indexed aesthetics. Use Display(aes=aes.Indexed(…)) to prepopulate the value-to-color mapping in the UI declaration. | `None` |
| aes | AesParam | Group-wise aesthetic overrides | `MISSING` |
| tooltips | dict\[str, str\] \| None | Optional static tooltips | `None` |
| view_box | tuple\[float, float, float, float\] \| None | Optional viewBox tuple | `None` |
| layers | dict\[str, list\[str\]\] \| None | Region or group IDs per layer, e.g. `{"underlay": [...], "overlay": [...], "annotation": [...], "hidden": [...]}` | `None` |
| legend | Legend \| None | A `Legend` drawn beside the map. Each `@render_map` draw shows the scale of that draw’s `Map(fill_color=...)`; `Map(legend=...)` replaces it. | `None` |
| width | str \| None | Container width (CSS) | `'100%'` |
| height | str \| None | Container height (CSS) | `'320px'` |
| class\_ | str \| None | Additional CSS classes | `None` |
| style | MutableMapping\[str, str\] \| None | Additional inline styles | `None` |

## Returns

| Name | Type    | Description                       |
|------|---------|-----------------------------------|
|      | TagList | TagList with the output container |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | `tooltips`, `layers`, or a group in `aes` or the mode’s `aes` names a region, group or layer the outline does not have. Given no `outline`, the map is checked when `@render_map` first draws it, and the error is raised there. |

## Examples

``` pycon
>>> from shinymap import output_map, aes, Outline
>>> from shinymap.mode import Display
>>> outline = Outline.from_dict({"r1": "M 0 0 L 10 10"})

>>> # Prepopulate color scale in UI declaration
>>> _ = output_map(
...     "status_map",
...     outline,
...     mode=Display(aes=aes.Indexed(
...         fill_color=["whitesmoke", "mediumseagreen", "orange", "crimson"]
...     ))
... )
```
