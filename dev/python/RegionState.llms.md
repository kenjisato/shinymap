# RegionState

``` python
RegionState(region_id, value=0, is_hovered=False)
```

Represents the state of a region for aesthetic resolution.

This class captures the state that affects which aesthetics are applied to a region during rendering.

## Attributes

| Name | Type | Description |
|----|----|----|
| region_id | str | The ID of the region |
| value | int | The region’s value (count, cycle state, etc.). Used for: - IndexedAesthetic lookup - Determining selection state (value \> 0 means selected) |
| is_hovered | bool | Whether the region is currently hovered |

## Examples

``` pycon
>>> from shinymap import RegionState
>>> RegionState("a", value=1).is_selected
True
```
