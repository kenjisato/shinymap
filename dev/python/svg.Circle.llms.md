# svg.Circle

``` python
svg.Circle()
```

Circle element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Circle: cx: Center x coordinate cy: Center y coordinate r: Radius fill: Fill color (preserved but not used by shinymap) stroke: Stroke color (preserved but not used by shinymap) stroke_width: Stroke width (preserved but not used by shinymap) … and all other svg.Circle attributes

## Note

Aesthetic attributes (fill, stroke, etc.) are preserved from SVG but NOT used by shinymap for rendering. Use Python API parameters (default_aesthetic, with_fill_color(), etc.) to control appearance.

## Examples

``` pycon
>>> circle = Circle(cx=100, cy=100, r=50)
>>> circle.bounds()
(50.0, 50.0, 150.0, 150.0)
```
