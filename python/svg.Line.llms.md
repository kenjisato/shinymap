# svg.Line

``` python
svg.Line()
```

Line element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Line: x1: Start x coordinate y1: Start y coordinate x2: End x coordinate y2: End y coordinate stroke: Stroke color (preserved but not used by shinymap) stroke_width: Stroke width (preserved but not used by shinymap) … and all other svg.Line attributes

## Examples

``` pycon
>>> line = Line(x1=0, y1=0, x2=100, y2=100)
>>> line.bounds()
(0.0, 0.0, 100.0, 100.0)
```
