# resolve_region

``` python
resolve_region(state, config)
```

Resolve the final aesthetic for a region given its state.

## This function walks the aesthetic hierarchy recursively

DEFAULT → BASE → SELECT (if selected) → HOVER (if hovered)

Each layer merges onto the previous, with RelativeExpr values resolved against the parent layer’s values.

When `config.aes_hover` is not given, hovering adds 1 to `stroke_width`, as the browser does for a map with no look at all. A map drawn with a `Wash` that sets no `hover=` does not change on hover; pass `aes_hover=None` to resolve a region as that map draws it.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| state | RegionState | The region’s current state (selected, hovered) | *required* |
| config | AestheticConfig | The aesthetic configuration (base, select, hover) | *required* |

## Returns

| Name | Type | Description |
|----|----|----|
|  | ShapeAesthetic | A fully resolved ShapeAesthetic with all properties set |

## Examples

``` pycon
>>> from shinymap import aes, PARENT, resolve_region, RegionState, AestheticConfig
>>> state = RegionState("region_1", value=1, is_hovered=True)  # value=1 means selected
>>> config = AestheticConfig(
...     aes_base=aes.Shape(stroke_width=2),
...     aes_select=aes.Shape(stroke_width=3, fill_color="khaki"),
...     aes_hover=aes.Shape(stroke_width=PARENT.stroke_width + 1),
... )
>>> resolved = resolve_region(state, config)
>>> resolved.stroke_width  # 3 (from select) + 1 (from hover) = 4
4.0
```
