# svg.Text

``` python
svg.Text()
```

Text element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Text. The map draws these: x: Text anchor x coordinate y: Text anchor y coordinate text: Text content (via Element.text field) font_size: Font size in viewBox units font_family, font_weight, font_style: As in SVG text_anchor: Horizontal alignment at x (“start”, “middle”, “end”) dominant_baseline: Vertical alignment at y (e.g. “middle”, “central”) transform: SVG transform, e.g. to rotate a label

In `Outline.from_dict` the same names are keys, e.g. `{"type": "text", "x": 50, "y": 50, "text": "A", "text_anchor": "middle"}`. The text color comes from `aes.Text`; `fill` and `stroke` on the element are preserved but not used by shinymap.

## Note

Bounds calculation for text is approximate (position only). True text bounds require font metrics which are not available without a text layout engine. This is sufficient for annotation layers but not for precise interactive text regions.

## Examples

``` pycon
>>> text = Text(x=100, y=100, text="Hello")
>>> text.bounds()  # Approximate bounds
(100.0, 100.0, 101.0, 101.0)
```
