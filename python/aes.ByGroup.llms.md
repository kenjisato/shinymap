# aes.ByGroup

``` python
aes.ByGroup(**groups)
```

Container for aesthetics by group/region name.

Used by input_map() and output_map() for group-wise configuration. ByGroup wraps ByState (row-first composition).

## Special group names

\_\_all: Default for all regions regardless of type (lowest priority) \_\_shape: Default for shape elements (medium priority) \_\_line: Default for line elements (medium priority) \_\_text: Default for text elements (medium priority) : Named groups from geometry metadata (high priority) : Individual region IDs (highest priority)

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| \*\*groups | ByState \| BaseAesthetic \| None \| MissingType | Mapping of group names to aesthetics. Values can be ByState for full state config, or single aesthetic for base only. | `{}` |

## Examples

``` pycon
>>> from shinymap import aes, PARENT

>>> _ = aes.ByGroup(
...     __all=aes.ByState(
...         base=aes.Shape(fill_color="gainsboro"),
...         hover=aes.Shape(stroke_width=PARENT.stroke_width + 1),
...     ),
...     coastal=aes.Shape(fill_color="royalblue"),  # base only shorthand
...     mountain=aes.ByState(
...         base=aes.Shape(fill_color="mediumseagreen"),
...         select=aes.Shape(fill_color="mediumaquamarine"),
...     ),
... )
```

## Methods

| Name | Description |
|----|----|
| [from_dict](#shinymap.aes.ByGroup.from_dict) | Convert dict to ByGroup. |
| [to_dict](#shinymap.aes.ByGroup.to_dict) | Convert to dict with type key, recursively converting nested aesthetics. |

### from_dict

``` python
aes.ByGroup.from_dict(d)
```

Convert dict to ByGroup.

Values can be ByState dicts or leaf aesthetic dicts.

### to_dict

``` python
aes.ByGroup.to_dict()
```

Convert to dict with type key, recursively converting nested aesthetics.
