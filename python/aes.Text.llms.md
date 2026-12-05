# aes.Text

``` python
aes.Text(
    fill_color=MISSING,
    fill_opacity=MISSING,
    stroke_color=MISSING,
    stroke_width=MISSING,
    stroke_dasharray=MISSING,
    non_scaling_stroke=MISSING,
)
```

Create text aesthetic (fill for color, stroke for outline).

Use for text labels where fill controls text color and stroke adds outline.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| fill_color | str \| None \| MissingType | Text color (e.g., “black”). None means “none” (transparent). | `MISSING` |
| fill_opacity | float \| RelativeExpr \| None \| MissingType | Text opacity (0.0 to 1.0), or RelativeExpr for parent-relative | `MISSING` |
| stroke_color | str \| None \| MissingType | Outline color (e.g., “white” for white outline). None means “none”. | `MISSING` |
| stroke_width | float \| RelativeExpr \| None \| MissingType | Outline width in viewBox units, or RelativeExpr for parent-relative values | `MISSING` |
| stroke_dasharray | str \| None \| MissingType | Outline dash pattern (rarely used for text) | `MISSING` |
| non_scaling_stroke | bool \| MissingType | If True, stroke width is in screen pixels (default: False) | `MISSING` |

## Returns

| Name | Type          | Description            |
|------|---------------|------------------------|
|      | TextAesthetic | TextAesthetic instance |

## Examples

``` pycon
>>> from shinymap import aes
>>> label_aes = aes.Text(fill_color="black", stroke_color="white", stroke_width=0.5)
```
