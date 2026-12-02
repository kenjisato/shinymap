# Wash

``` python
Wash(shape=MISSING, line=MISSING, text=MISSING)
```

Create configured map functions with custom default aesthetics.

Wash() is like preparing a watercolor canvas - it sets the foundational layer that all maps in your app will build upon.

## Parameters

shape Aesthetics for shape elements (Circle, Rect, Path, Polygon, Ellipse). Can be: - ByState: Full state configuration (base, select, hover) - ShapeAesthetic: Base state only (via aes.Shape()) - dict: Shorthand for base state (e.g., {“fill_color”: “#f0f9ff”}) - None: Shapes invisible/disabled - MISSING: Inherit library defaults line Aesthetics for line elements. Same value types as shape. text Aesthetics for text elements. Same value types as shape.

## Returns

WashResult An object with configured input_map, output_map, and render_map methods that use the wash’s default aesthetics.

## Notes

Wash() only understands element types (shape, line, text). Group-specific aesthetics (like “coastal”, “mountain”) should be specified in input_map/output_map using the aes parameter with ByGroup.

## Examples

> > > from shinymap import Wash, aes, Outline from shinymap.relative import PARENT
> > >
> > > # Full form with ByState for each element type
> > >
> > > wc = Wash( … shape=aes.ByState( … base=aes.Shape(fill_color=“#f0f9ff”, stroke_color=“#0369a1”), … select=aes.Shape(fill_color=“#7dd3fc”), … hover=aes.Shape(stroke_width=PARENT.stroke_width + 2), … ), … line=aes.ByState( … base=aes.Line(stroke_color=“#0369a1”), … hover=aes.Line(stroke_width=PARENT.stroke_width + 1), … ), … text=aes.Text(fill_color=“#0c4a6e”), \# base only shorthand … )
> > >
> > > # Dict shorthand for simple base-only configuration
> > >
> > > wc = Wash( … shape={“fill_color”: “#f0f9ff”, “stroke_color”: “#0369a1”}, … line={“stroke_color”: “#0369a1”}, … )
> > >
> > > # Use the configured functions
> > >
> > > outline = Outline.from_dict({“r1”: “M 0 0 L 10 10”}) \_ = wc.input_map(“region”, outline, mode=“single”)
