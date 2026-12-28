"""Shiny UI components for shinymap with library defaults.

This module provides pre-configured UI functions using sensible library defaults.
For custom aesthetics, use the `uicore.Wash` factory directly.

Usage:
    from shinymap.ui import input_map, output_map, update_map
    from shinymap import render_map  # decorator, at top-level

    # UI layer
    input_map("region", outline, mode="single")
    output_map("my_map", outline)

    # Server layer
    @render_map
    def my_map():
        return Map().with_value(counts)

    # Update existing map
    update_map("region", value={})  # clear the selection
"""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import TYPE_CHECKING

from htmltools import TagList

from .. import aes
from ..relative import PARENT
from ..uicore import Wash, update_map

if TYPE_CHECKING:
    from ..outline import Outline

# =============================================================================
# Default wash with sensible library defaults
# =============================================================================

# The library's default look for input_map/output_map; the browser has no defaults of
# its own beyond a neutral fallback (DEFAULT_AESTHETIC_VALUES in types.ts). A custom
# Wash() starts blank; default_wash.glaze() starts from this look (#170).
default_wash = Wash(
    shape=aes.ByState(
        base=aes.Shape(
            fill_color="#e2e8f0",  # slate-200: neutral base
            stroke_color="#94a3b8",  # slate-400: subtle border
            stroke_width=0.5,
        ),
        select=aes.Shape(
            fill_color="#bfdbfe",  # blue-200: selected highlight
            stroke_color="#1e40af",  # blue-800: strong border
            stroke_width=1,
        ),
        hover=aes.Shape(
            stroke_color="#475569",  # slate-600: darker border on hover
            stroke_width=PARENT.stroke_width + 0.5,
        ),
    ),
    line=aes.ByState(
        base=aes.Line(
            stroke_color="#94a3b8",  # slate-400
            stroke_width=0.5,
        ),
        hover=aes.Line(stroke_width=PARENT.stroke_width + 1),
    ),
    text=aes.Text(
        fill_color="#1e293b",  # slate-800
    ),
)

"""The look every map gets unless you make your own `Wash`.

Regions are light gray with a gray border; a selected region is light blue
with a dark blue border; hovering darkens the border and makes it 0.5 wider.
Lines are thin gray, and text is dark gray.

`shinymap.input_map`, `output_map` and `render_map` are its methods. To change
a few colors and keep the rest of this look, use `default_wash.glaze()`;
`Wash()` instead starts blank. Use it where a function takes a wash, for
example to draw a static picture with the default look with
`default_wash.build()`:

Examples:
    ```pycon
    >>> from shinymap import Outline, StillLife, default_wash
    >>> outline = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})
    >>> svg = StillLife(default_wash.build(outline, value={"a": 1})).to_svg()
    >>> svg.startswith("<svg")
    True

    ```
"""

# Public API functions use the default wash
input_map = default_wash.input_map
output_map = default_wash.output_map
render_map = default_wash.render_map
swatches = default_wash.swatches


# =============================================================================
# Sugar functions: Shiny-aligned naming for common use cases
# =============================================================================


def input_radio_buttons(
    id: str,
    outline: Outline,
    *,
    tooltips: dict[str, str] | None = None,
    selected: str | None = None,
    view_box: tuple[float, float, float, float] | None = None,
    width: str | None = "100%",
    height: str | None = "320px",
    class_: str | None = None,
    style: MutableMapping[str, str] | None = None,
) -> TagList:
    """Visual radio buttons using map regions.

    Single-selection mode: clicking a region selects it, clicking another
    deselects the previous one. Returns `str | None` (selected region ID).

    This is a sugar function for `input_map(..., mode="single")`. It always uses
    the default look. For colors (``aes=``) or a key (``legend=``), call
    ``input_map(id, outline, mode="single", ...)`` instead; write ``selected="a"``
    there as ``value={"a": 1}``. With a wash of your own, call its ``input_map``
    the same way. Layers come from the outline (`Outline.move_layer`), so this
    function follows them as they are.

    Args:
        id: Input ID for Shiny
        outline: Outline object with regions
        tooltips: Region tooltips as {region_id: tooltip_text}
        selected: Initially selected region ID
        view_box: Override viewBox tuple
        width: Container width (CSS)
        height: Container height (CSS)
        class_: Additional CSS classes
        style: Additional inline styles

    Returns:
        TagList with the map component

    Examples:
        ```pycon
        >>> from shinymap import input_radio_buttons
        >>> from shinymap.outline import Outline

        >>> geo = Outline.from_dict({"r1": "M 0 0 L 10 10"})
        >>> _ = input_radio_buttons("region", geo)

        ```
    """
    value = {selected: 1} if selected else None
    return input_map(
        id,
        outline,
        "single",
        tooltips=tooltips,
        value=value,
        view_box=view_box,
        width=width,
        height=height,
        class_=class_,
        style=style,
    )


def input_checkbox_group(
    id: str,
    outline: Outline,
    *,
    tooltips: dict[str, str] | None = None,
    selected: list[str] | None = None,
    view_box: tuple[float, float, float, float] | None = None,
    width: str | None = "100%",
    height: str | None = "320px",
    class_: str | None = None,
    style: MutableMapping[str, str] | None = None,
) -> TagList:
    """Visual checkbox group using map regions.

    Multiple-selection mode: clicking toggles selection state.
    Returns `tuple[str, ...]` (the selected region IDs).

    This is a sugar function for `input_map(..., mode="multiple")`. It always uses
    the default look. For colors (``aes=``) or a key (``legend=``), call
    ``input_map(id, outline, mode="multiple", ...)`` instead; write
    ``selected=["a", "b"]`` there as ``value={"a": 1, "b": 1}``. With a wash of
    your own, call its ``input_map`` the same way. Layers come from the outline
    (`Outline.move_layer`), so this function follows them as they are.

    Args:
        id: Input ID for Shiny
        outline: Outline object with regions
        tooltips: Region tooltips as {region_id: tooltip_text}
        selected: Initially selected region IDs
        view_box: Override viewBox tuple
        width: Container width (CSS)
        height: Container height (CSS)
        class_: Additional CSS classes
        style: Additional inline styles

    Returns:
        TagList with the map component

    Examples:
        ```pycon
        >>> from shinymap import input_checkbox_group
        >>> from shinymap.outline import Outline

        >>> geo = Outline.from_dict({"a": "M 0 0 L 10 10", "b": "M 10 10 L 20 20"})
        >>> _ = input_checkbox_group("regions", geo, selected=["a", "b"])

        ```
    """
    value = {rid: 1 for rid in selected} if selected else None
    return input_map(
        id,
        outline,
        "multiple",
        tooltips=tooltips,
        value=value,
        view_box=view_box,
        width=width,
        height=height,
        class_=class_,
        style=style,
    )


# Re-export update_map for convenience
__all__ = [
    "input_map",
    "output_map",
    "render_map",
    "update_map",
    "input_radio_buttons",
    "input_checkbox_group",
    "default_wash",
    "swatches",
]
