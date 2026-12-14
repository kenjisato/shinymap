# Wash

``` python
Wash(shape=MISSING, line=MISSING, text=MISSING)
```

Create configured map functions with custom default aesthetics.

Wash() is like preparing a watercolor canvas - it sets the foundational layer that all maps in your app will build upon.

A wash starts blank: only the states you set have a look. If you leave out `select` or `hover`, selected or hovered regions look like the others. To change a few colors and keep the default hover and selection looks, start from the default wash instead: `default_wash.glaze(shape=...)`.

## Parameters

shape Aesthetics for shape elements (Circle, Rect, Path, Polygon, Ellipse). Can be: - ByState: Full state configuration (base, select, hover) - ShapeAesthetic: Base state only (via aes.Shape()) - dict: Shorthand for base state (e.g., {“fill_color”: “aliceblue”}) - None: Shapes invisible/disabled - MISSING (left out): the built-in base look, no select or hover look line Aesthetics for line elements. Same value types as shape. text Aesthetics for text elements. Same value types as shape.

## Returns

WashResult An object with configured input_map, output_map, and render_map methods that use the wash’s default aesthetics.

## Notes

Wash() only understands element types (shape, line, text). Group-specific aesthetics (like “coastal”, “mountain”) should be specified in input_map/output_map using the aes parameter with ByGroup.

## Examples

> > > from shinymap import Wash, aes, Outline from shinymap.relative import PARENT
> > >
> > > # Full form with ByState for each element type
> > >
> > > wc = Wash( … shape=aes.ByState( … base=aes.Shape(fill_color=“aliceblue”, stroke_color=“steelblue”), … select=aes.Shape(fill_color=“lightskyblue”), … hover=aes.Shape(stroke_width=PARENT.stroke_width + 2), … ), … line=aes.ByState( … base=aes.Line(stroke_color=“steelblue”), … hover=aes.Line(stroke_width=PARENT.stroke_width + 1), … ), … text=aes.Text(fill_color=“midnightblue”), \# base only shorthand … )
> > >
> > > # Dict shorthand for simple base-only configuration
> > >
> > > wc = Wash( … shape={“fill_color”: “aliceblue”, “stroke_color”: “steelblue”}, … line={“stroke_color”: “steelblue”}, … )
> > >
> > > # Use the configured functions
> > >
> > > outline = Outline.from_dict({“r1”: “M 0 0 L 10 10”}) \_ = wc.input_map(“region”, outline, mode=“single”)
