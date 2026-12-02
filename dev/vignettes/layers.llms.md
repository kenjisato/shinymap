# Layers and Lines

An SVG draws later elements on top of earlier ones. shinymap uses that to keep important outlines visible: it draws the map in layers, and it redraws selected and hovered regions on top so that their borders are never covered by a neighbour.

## The layers, bottom to top

Each picture adds one layer to the previous one.

![A light blue background rectangle](../images/generated/layer-1-underlay.svg)

1\. underlay

![Hexagon grid on the background](../images/generated/layer-2-base.svg)

2\. base

![A blue river line drawn over the grid](../images/generated/layer-3-overlay.svg)

3\. overlay

![Two selected hexagons drawn over the river](../images/generated/layer-4-select.svg)

4\. selection

![A hovered hexagon outlined above the selection](../images/generated/layer-5-hover.svg)

5\. hover

![An orange marker drawn above the hovered hexagon](../images/generated/layer-6-annotation.svg)

6\. annotation

| Layer | What goes there | Clickable |
|----|----|----|
| underlay | backgrounds, sea, frames | no |
| base | the regions users click | **yes** |
| overlay | borders, dividers, rivers, grids | no |
| selection | copies of the selected regions, in the select look | no (clicks pass through) |
| hover | a copy of the hovered region, in the hover look | no (clicks pass through) |
| annotation | labels and marks that must stay on top of everything | no |

Regions in the `hidden` layer are not drawn at all.

## Putting regions on a layer

A region’s layer is recorded in the outline’s metadata; its ID does not matter. Use `move_layer` to set it:

``` python
outline = (
    Outline.from_svg("map.svg")
    .move_layer("underlay", "_background")
    .move_layer("overlay", "_river", "_borders")
)
```

`layers=` on `input_map()` / `output_map()` does the same for one map: `layers={"overlay": ["_river"]}`. The keys are singular: `underlay`, `overlay`, `annotation`, `hidden`.

## Lines need `path_as_line`

An SVG `<path>` can be a filled shape or a line; the path data alone does not say which. Unless told otherwise, shinymap fills paths as shapes. An open path such as a river then turns into a filled area:

![The river path filled in gray, covering part of the grid](../images/generated/line-as-shape.svg)

Without `path_as_line`

![The river drawn as a blue line](../images/generated/line-as-line.svg)

With `path_as_line("_river")`

``` python
outline = outline.path_as_line("_river").move_layer("overlay", "_river")
```

Lines get the line look (`aes.Line`, or `Wash(line=...)`) and no fill. The sketch app (`python -m shinymap.kit.sketch`) suggests likely lines for you: open paths and paths with `fill="none"`.
