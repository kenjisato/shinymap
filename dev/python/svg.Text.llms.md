# svg.Text

``` python
svg.Text()
```

Text element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Text: x: Text anchor x coordinate y: Text anchor y coordinate text: Text content (via Element.text field) font_size: Font size (preserved but not used by shinymap) font_family: Font family (preserved but not used by shinymap) fill: Text color (preserved but not used by shinymap) … and all other svg.Text attributes

## Note

Bounds calculation for text is approximate (position only). True text bounds require font metrics which are not available without a text layout engine. This is sufficient for annotation layers but not for precise interactive text regions.

## Examples

``` pycon
>>> text = Text(x=100, y=100, text="Hello")
>>> text.bounds()  # Approximate bounds
(100.0, 100.0, 101.0, 101.0)
```
