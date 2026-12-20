# aes.Indexed

``` python
aes.Indexed(
    fill_color=None,
    fill_opacity=None,
    stroke_color=None,
    stroke_width=None,
    stroke_dasharray=None,
)
```

Create indexed aesthetic for multi-state modes (Cycle, Count).

Each property can be a single value (applied to all states) or a list of values indexed by state: - For Single/Multiple: index 0 = off, index 1 = on - For Cycle mode: index = count % n (wrapping) - For Count mode: index = min(count, len(list) - 1) (clamping)

IMPORTANT: Index 0 is used as the base aesthetic for ALL regions. This ensures never-touched regions and count=0 regions look the same.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| fill_color | str \| list\[str\] \| None | Single color or list of colors indexed by state. | `None` |
| fill_opacity | float \| list\[float\] \| None | Single value or list of opacities (0.0-1.0). | `None` |
| stroke_color | str \| list\[str\] \| None | Optional stroke color(s). | `None` |
| stroke_width | float \| list\[float\] \| None | Optional stroke width(s). | `None` |
| stroke_dasharray | str \| list\[str\] \| None | Optional dash pattern(s) for line styling. | `None` |

## Returns

| Name | Type             | Description               |
|------|------------------|---------------------------|
|      | IndexedAesthetic | IndexedAesthetic instance |

## Examples

``` pycon
>>> from shinymap import aes

>>> # Two-state (off/on) with different colors
>>> _ = aes.Indexed(fill_color=["gainsboro", "royalblue"])

>>> # Heat map with opacity gradient
>>> from shinymap.utils import linspace
>>> _ = aes.Indexed(fill_color="darkorange", fill_opacity=linspace(0.0, 1.0, num=6))

>>> # Four states: gray, then three colors
>>> _ = aes.Indexed(fill_color=["gainsboro", "orangered", "gold", "royalblue"])
```
