"""Sequential color palettes for ordered/continuous data.

These palettes progress from light to dark, suitable for count data,
heat maps, or any data with natural ordering.

They follow Color Universal Design (CUD): each palette stays in one hue and its
luminance falls at every step, so the order reads the same under protanopia,
deuteranopia and tritanopia.

Source: the single-hue HCL palettes of R's ``hcl.colors()``, light to dark; the
values are ``hcl.colors(7, "Blues 3" | "Greens 3" | "Oranges", rev = TRUE)``
from R 4.6.1. Design rules: Zeileis, A. & Murrell, P. (2023), "Coloring in R's
Blind Spot", The R Journal, https://doi.org/10.32614/RJ-2023-071 .
"""

from __future__ import annotations

# Blue sequential (light to dark), hcl.colors "Blues 3"
SEQUENTIAL_BLUE = [
    "#f9f9f9",
    "#d8e9ff",
    "#adccf6",
    "#79abe2",
    "#2c86ca",
    "#005d9a",
    "#00366c",
]
"""Seven blues, light to dark. Default of ``scale_sequential`` and ``scale_continuous``."""

# Green sequential (light to dark), hcl.colors "Greens 3"
SEQUENTIAL_GREEN = [
    "#f9f9f9",
    "#d9f1de",
    "#acddb6",
    "#74c286",
    "#20a14e",
    "#0d7434",
    "#004616",
]
"""Seven greens, light to dark."""

# Orange sequential (light to dark), hcl.colors "Oranges"
SEQUENTIAL_ORANGE = [
    "#fef5ec",
    "#ffdebf",
    "#ffbb80",
    "#f7921e",
    "#e96200",
    "#b84200",
    "#802a07",
]
"""Seven oranges, light to dark."""

__all__ = ["SEQUENTIAL_BLUE", "SEQUENTIAL_GREEN", "SEQUENTIAL_ORANGE"]
