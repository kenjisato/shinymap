# aes.Line

``` python
aes.Line(
    stroke_color=MISSING,
    stroke_width=MISSING,
    stroke_dasharray=MISSING,
    non_scaling_stroke=MISSING,
)
```

Create line aesthetic (stroke only, no fill).

Use for line elements where only stroke properties are relevant.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| stroke_color | str \| None \| MissingType | Stroke color (e.g., “gainsboro”). None means “none” in SVG. | `MISSING` |
| stroke_width | float \| RelativeExpr \| None \| MissingType | Stroke width in viewBox units, or RelativeExpr for parent-relative values | `MISSING` |
| stroke_dasharray | str \| None \| MissingType | Dash pattern (e.g., “5,5” for dashed). Use aes.line constants. | `MISSING` |
| non_scaling_stroke | bool \| MissingType | If True, stroke width is in screen pixels (default: False) | `MISSING` |

## Returns

| Name | Type          | Description            |
|------|---------------|------------------------|
|      | LineAesthetic | LineAesthetic instance |

## Examples

``` pycon
>>> from shinymap import aes
>>> grid_aes = aes.Line(stroke_color="gainsboro", stroke_dasharray=aes.line.dashed)
```
