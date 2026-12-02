# resolve_region

``` python
resolve_region(state, config)
```

Resolve the final aesthetic for a region given its state.

## This function walks the aesthetic hierarchy recursively

DEFAULT → BASE → GROUP → SELECT (if selected) → HOVER (if hovered)

Each layer merges onto the previous, with RelativeExpr values resolved against the parent layer’s values.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| state | RegionState | The region’s current state (selected, hovered, group) | *required* |
| config | AestheticConfig | The aesthetic configuration (base, select, hover, group aesthetics) | *required* |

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
...     aes_select=aes.Shape(stroke_width=3, fill_color="#fef08a"),
...     aes_hover=aes.Shape(stroke_width=PARENT.stroke_width + 1),
... )
>>> resolved = resolve_region(state, config)
>>> resolved.stroke_width  # 3 (from select) + 1 (from hover) = 4
4.0
```
