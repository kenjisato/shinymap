# aes.Path

``` python
aes.Path(
    kind=MISSING,
    fill_color=MISSING,
    fill_opacity=MISSING,
    stroke_color=MISSING,
    stroke_width=MISSING,
    stroke_dasharray=MISSING,
    non_scaling_stroke=MISSING,
)
```

Create path aesthetic (flexible: can be filled or stroke-only).

Use for elements that may represent either shapes (filled) or lines (stroke-only). Unlike Shape or Line, Path provides full control over all properties without implying how the element should be rendered.

This is particularly useful for: - Path elements imported from SVG with fill=“none” (semantically lines) - Grid lines or dividers drawn with path notation - Elements where you want explicit control over both fill and stroke

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| kind | PathKind \| MissingType | Semantic type for default aesthetic resolution (“shape”, “line”, “text”). When set, Wash() applies the corresponding type’s defaults. Use “line” for paths that are semantically lines (grid, dividers). | `MISSING` |
| fill_color | str \| None \| MissingType | Fill color. None means “none” (stroke-only, no fill). | `MISSING` |
| fill_opacity | float \| RelativeExpr \| None \| MissingType | Fill opacity (0.0 to 1.0), or RelativeExpr for parent-relative | `MISSING` |
| stroke_color | str \| None \| MissingType | Stroke color (e.g., “black”). None means “none” (no stroke). | `MISSING` |
| stroke_width | float \| RelativeExpr \| None \| MissingType | Stroke width in viewBox units, or RelativeExpr for parent-relative | `MISSING` |
| stroke_dasharray | str \| None \| MissingType | Dash pattern (e.g., “5,5” for dashed). Use aes.line constants. | `MISSING` |
| non_scaling_stroke | bool \| MissingType | If True, stroke width is in screen pixels (default: False) | `MISSING` |

## Returns

| Name | Type          | Description            |
|------|---------------|------------------------|
|      | PathAesthetic | PathAesthetic instance |

## Examples

``` pycon
>>> from shinymap import aes
>>> # Path used as a line (apply line defaults from wash)
>>> divider_aes = aes.Path(kind="line", stroke_color="black")
>>> # Path with explicit no-fill (stroke only)
>>> border_aes = aes.Path(fill_color=None, stroke_color="black", stroke_width=1)
>>> # Path used as a shape (filled)
>>> region_aes = aes.Path(fill_color="royalblue", stroke_color="white")
```
