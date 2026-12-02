# outline.export_svg

``` python
outline.export_svg(
    outline,
    output_path,
    viewbox=MISSING,
    width=MISSING,
    height=MISSING,
    include_ids=True,
)
```

Export shinymap outline to SVG file.

This function preserves original SVG aesthetics (fill, stroke, etc.) from the outline. Useful for round-tripping outline or exporting modified outline after relabeling/merging operations.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| outline | Outline | Outline object to export | *required* |
| output_path | str \| PathType | Path to write SVG file | *required* |
| viewbox | str \| MissingType | ViewBox string (default: use outline.viewbox() method) | `MISSING` |
| width | int \| str \| MissingType | SVG width attribute (default: extract from viewBox) | `MISSING` |
| height | int \| str \| MissingType | SVG height attribute (default: extract from viewBox) | `MISSING` |
| include_ids | bool | Add id attributes to elements (default: True) | `True` |

## Examples

``` pycon
>>> from shinymap.outline import Outline, export_svg
>>> outline = Outline.from_svg("input.svg")  # doctest: +SKIP

>>> # Basic export preserving original aesthetics
>>> export_svg(outline, "output.svg")  # doctest: +SKIP

>>> # Export with custom viewBox
>>> export_svg(outline, "custom.svg", viewbox="0 0 1000 1000")  # doctest: +SKIP

>>> # Export without id attributes
>>> export_svg(outline, "no_ids.svg", include_ids=False)  # doctest: +SKIP
```

## Note

Exported SVG preserves aesthetic attributes (fill, stroke, etc.) from the original outline. These aesthetics are NOT used by shinymap for interactive rendering - they’re preserved for SVG export only.
