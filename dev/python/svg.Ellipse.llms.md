# svg.Ellipse

``` python
svg.Ellipse()
```

Ellipse element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Ellipse: cx: Center x coordinate cy: Center y coordinate rx: Horizontal radius ry: Vertical radius fill: Fill color (preserved but not used by shinymap) stroke: Stroke color (preserved but not used by shinymap) … and all other svg.Ellipse attributes

## Examples

``` pycon
>>> ellipse = Ellipse(cx=100, cy=100, rx=50, ry=30)
>>> ellipse.bounds()
(50.0, 70.0, 150.0, 130.0)
```
