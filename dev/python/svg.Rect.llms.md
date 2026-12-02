# svg.Rect

``` python
svg.Rect()
```

Rectangle element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Rect: x: Top-left x coordinate y: Top-left y coordinate width: Rectangle width height: Rectangle height rx: Horizontal corner radius (optional) ry: Vertical corner radius (optional) fill: Fill color (preserved but not used by shinymap) stroke: Stroke color (preserved but not used by shinymap) … and all other svg.Rect attributes

## Examples

``` pycon
>>> rect = Rect(x=10, y=20, width=100, height=80)
>>> rect.bounds()
(10.0, 20.0, 110.0, 100.0)
```
