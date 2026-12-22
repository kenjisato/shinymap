# Wash

``` python
Wash(shape=MISSING, line=MISSING, text=MISSING)
```

Create configured map functions with custom default aesthetics.

Wash() is like preparing a watercolor canvas - it sets the foundational layer that all maps in your app will build upon.

A wash starts blank: only the states you set have a look. If you leave out `select` or `hover`, selected or hovered regions look like the others. To change a few colors and keep the default hover and selection looks, start from the default wash instead: `default_wash.glaze(shape=...)`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| shape | ByState\[ShapeAesthetic\] \| ShapeAesthetic \| dict\[str, Any\] \| None \| MissingType | Aesthetics for shape elements (Circle, Rect, Path, Polygon, Ellipse): an `aes.ByState` (base, select and hover), an `aes.Shape()` (base only), a `dict` as shorthand for the base (e.g. `{"fill_color": "aliceblue"}`), or `None`. Left out or `None`, shapes get the built-in base look and no select or hover look. A wash does not hide shapes: to hide regions, move them to the outline’s hidden layer (`outline.move_layer("hidden", ...)`). | `MISSING` |
| line | ByState\[LineAesthetic\] \| LineAesthetic \| dict\[str, Any\] \| None \| MissingType | Aesthetics for line elements. Same value types as `shape`. | `MISSING` |
| text | ByState\[TextAesthetic\] \| TextAesthetic \| dict\[str, Any\] \| None \| MissingType | Aesthetics for text elements. Same value types as `shape`. | `MISSING` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | WashResult | A `WashResult` whose `input_map`, `output_map` and `render_map` use this look. |

## Note

`Wash()` only knows element types (shape, line, text). Give group-specific aesthetics (like “coastal”, “mountain”) to `input_map` or `output_map` with `aes=aes.ByGroup(...)`.

## Examples

``` pycon
>>> from shinymap import Wash, aes, Outline
>>> from shinymap.relative import PARENT
>>>
>>> # Full form with ByState for each element type
>>> wc = Wash(
...     shape=aes.ByState(
...         base=aes.Shape(fill_color="aliceblue", stroke_color="steelblue"),
...         select=aes.Shape(fill_color="lightskyblue"),
...         hover=aes.Shape(stroke_width=PARENT.stroke_width + 2),
...     ),
...     line=aes.ByState(
...         base=aes.Line(stroke_color="steelblue"),
...         hover=aes.Line(stroke_width=PARENT.stroke_width + 1),
...     ),
...     text=aes.Text(fill_color="midnightblue"),  # base only shorthand
... )
>>>
>>> # Dict shorthand for simple base-only configuration
>>> wc = Wash(
...     shape={"fill_color": "aliceblue", "stroke_color": "steelblue"},
...     line={"stroke_color": "steelblue"},
... )
>>>
>>> # Use the configured functions
>>> outline = Outline.from_dict({"r1": "M 0 0 L 10 10"})
>>> _ = wc.input_map("region", outline, mode="single")
```
