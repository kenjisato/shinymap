# AestheticConfig

``` python
AestheticConfig(aes_base=None, aes_select=None, aes_hover=MISSING)
```

Configuration for aesthetic resolution.

Contains all the aesthetic settings that can be applied to regions. This mirrors the props passed to InputMap/OutputMap components.

## Attributes

| Name | Type | Description |
|----|----|----|
| aes_base | BaseAesthetic \| None | Base aesthetic for all regions |
| aes_select | BaseAesthetic \| None | Aesthetic override for selected regions |
| aes_hover | BaseAesthetic \| None \| MissingType | Aesthetic for hovered regions (None = disabled) |

## Examples

``` pycon
>>> from shinymap import AestheticConfig, RegionState, aes, resolve_region
>>> config = AestheticConfig(
...     aes_base=aes.Shape(fill_color="gainsboro"),
...     aes_select=aes.Shape(fill_color="royalblue"),
...     aes_hover=None,
... )
>>> resolve_region(RegionState("a", value=1), config).fill_color
'royalblue'
```
