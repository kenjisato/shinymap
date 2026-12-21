# default_wash

`default_wash`

Functions configured by Wash().

Provides configured versions of input_map, output_map, and render_map that use the Wash’s default aesthetics. `Wash()` returns one, and `shinymap.default_wash` is one.

## Examples

``` pycon
>>> from shinymap import Outline, StillLife, Wash, aes
>>> wash = Wash(shape=aes.Shape(fill_color="aliceblue"))
>>> outline = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})
>>> StillLife(wash.build(outline)).aes("a")["fill_color"]
'aliceblue'
```
