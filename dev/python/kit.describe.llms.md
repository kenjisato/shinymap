# kit.describe

``` python
kit.describe(outline, exclude=None, **kwargs)
```

Generate Text elements with region IDs at each region’s center.

Creates a Regions dict containing Text elements positioned at the center of each region’s bounding box. These can be added to the outline using glaze() to create a reference SVG with ID labels.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| outline | Outline | Source outline to generate labels for | *required* |
| exclude | list\[str\] \| None | Region IDs to skip (e.g., overlays, hidden regions) | `None` |
| \*\*kwargs | Any | Additional attributes passed to Text elements. font_size can be absolute (e.g., “5”) or percentage of smaller viewBox dimension (e.g., “3%”). Default is “3%”. Other options: fill, text_anchor, etc. | `{}` |

## Returns

| Name | Type    | Description                                                   |
|------|---------|---------------------------------------------------------------|
|      | Regions | Regions dict with Text elements keyed as “*label*{region_id}” |

## Examples

``` python
from shinymap import Outline
from shinymap.kit import describe, glaze

outline = Outline.from_svg("map.svg")
labels = describe(outline, exclude=outline.overlay_ids())
labeled = glaze(outline, labels)

# Custom styling with absolute font size
labels = describe(outline, font_size="5", fill="red")

# Percentage-based font size (2% of smaller viewBox dimension)
labels = describe(outline, font_size="2%")
```
