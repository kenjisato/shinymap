# kit.glaze

``` python
kit.glaze(outline, regions, as_underlay=False)
```

Add regions as overlay (default) or underlay to an existing outline.

Merges additional regions into an outline and assigns them to the specified layer. Useful for adding annotations, labels, or other decorations to an existing map.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| outline | Outline | Base outline to add regions to | *required* |
| regions | Regions \| Outline | Regions to add (Regions dict or Outline object) | *required* |
| as_underlay | bool | If True, add as underlay; if False (default), add as overlay | `False` |

## Returns

| Name | Type    | Description                                        |
|------|---------|----------------------------------------------------|
|      | Outline | New Outline with regions merged and layer assigned |

## Examples

``` python
from shinymap import Outline, Regions
from shinymap.svg import Text
from shinymap.kit import glaze

# Add labels as overlay (default)
outline = Outline.from_svg("map.svg")
labels = Regions({"_note": [Text(x=50, y=50, text="Note")]})
annotated = glaze(outline, labels)

# Add background as underlay
background = Regions({"_bg": [...]})
with_bg = glaze(outline, background, as_underlay=True)
```
