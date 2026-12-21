# preview_region

``` python
preview_region(state, config)
```

Preview the aesthetic resolution for a region with verbose output.

Shows how aesthetics are inherited and resolved at each layer, displaying ALL properties at each step. Hover resolves as in `resolve_region`.

## Parameters

| Name   | Type            | Description                 | Default    |
|--------|-----------------|-----------------------------|------------|
| state  | RegionState     | The region’s current state  | *required* |
| config | AestheticConfig | The aesthetic configuration | *required* |

## Returns

| Name | Type | Description                                             |
|------|------|---------------------------------------------------------|
|      | str  | A formatted string showing the resolution at each layer |

## Examples

``` pycon
>>> from shinymap import aes, PARENT, preview_region, RegionState, AestheticConfig
>>> state = RegionState("region_1", value=1, is_hovered=True)  # value=1 means selected
>>> config = AestheticConfig(
...     aes_base=aes.Shape(stroke_width=2),
...     aes_select=aes.Shape(stroke_width=3),
...     aes_hover=aes.Shape(stroke_width=PARENT.stroke_width + 1),
... )
>>> print(preview_region(state, config))  # doctest: +SKIP
```
