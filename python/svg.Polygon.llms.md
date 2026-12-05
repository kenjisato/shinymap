# svg.Polygon

``` python
svg.Polygon()
```

Polygon element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Polygon: points: List of coordinates \[x1, y1, x2, y2, …\]. In a dict for `from_dict()` it may also be an SVG points string (“0,0 10,0 5,8”). fill: Fill color (preserved but not used by shinymap) stroke: Stroke color (preserved but not used by shinymap) … and all other svg.Polygon attributes

## Examples

``` pycon
>>> polygon = Polygon(points=[0, 0, 100, 0, 100, 100, 0, 100])
>>> polygon.bounds()
(0.0, 0.0, 100.0, 100.0)
```
