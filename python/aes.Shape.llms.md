# aes.Shape

``` python
aes.Shape(
    fill_color=MISSING,
    fill_opacity=MISSING,
    stroke_color=MISSING,
    stroke_width=MISSING,
    stroke_dasharray=MISSING,
    non_scaling_stroke=MISSING,
)
```

Create shape aesthetic (fill and stroke).

Use for filled shapes like circles, rectangles, paths, polygons.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| fill_color | str \| None \| MissingType | Fill color (e.g., “royalblue”). None means “none” (transparent). | `MISSING` |
| fill_opacity | float \| RelativeExpr \| None \| MissingType | Fill opacity (0.0 to 1.0), or RelativeExpr for parent-relative | `MISSING` |
| stroke_color | str \| None \| MissingType | Stroke color (e.g., “black”). None means “none”. | `MISSING` |
| stroke_width | float \| RelativeExpr \| None \| MissingType | Stroke width in viewBox units, or RelativeExpr for parent-relative values | `MISSING` |
| stroke_dasharray | str \| None \| MissingType | Dash pattern (e.g., “5,5”). Use linestyle constants. | `MISSING` |
| non_scaling_stroke | bool \| MissingType | If True, stroke width is in screen pixels (default: False) | `MISSING` |

## Returns

| Name | Type           | Description             |
|------|----------------|-------------------------|
|      | ShapeAesthetic | ShapeAesthetic instance |

## Examples

``` pycon
>>> from shinymap import aes
>>> region_aes = aes.Shape(fill_color="royalblue", stroke_color="black", stroke_width=1)
```
