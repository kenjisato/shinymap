"""Qualitative color palettes for categorical data.

``QUALITATIVE`` is the Okabe–Ito palette without its black: seven hues that
follow Color Universal Design (CUD), staying distinct under protanopia,
deuteranopia and tritanopia. R uses the same palette as the default of
``palette.colors()`` (Zeileis & Murrell 2023, "Coloring in R's Blind Spot",
The R Journal, https://doi.org/10.32614/RJ-2023-071).

Source: Okabe, M. & Ito, K. (2008), "Color Universal Design (CUD): How to make
figures and presentations that are friendly to colorblind people",
https://jfly.uni-koeln.de/color/ ; the order follows Wong, B. (2011),
"Points of view: Color blindness", Nature Methods 8, 441.
"""

from __future__ import annotations

# Okabe–Ito, in Wong's order, black left out (it hides region outlines and labels)
QUALITATIVE = [
    "#e69f00",  # orange
    "#56b4e9",  # sky blue
    "#009e73",  # bluish green
    "#f0e442",  # yellow
    "#0072b2",  # blue
    "#d55e00",  # vermillion
    "#cc79a7",  # reddish purple
]
"""Seven hues for categories (Okabe–Ito without black). Default of ``scale_qualitative``."""

__all__ = ["QUALITATIVE"]
