"""Cycle mode color palettes for multi-state selection.

These palettes are designed for Cycle mode where clicks cycle through
a fixed number of states with wrapping (state → state+1 → ... → 0).

A palette is used from index 0, and the index → color mapping reads naturally:
none to critical, disagree to agree. Which state a region starts in is part of
each study's design, set with the input's ``value=``, not by the palette.

They follow Color Universal Design (CUD): no two states differ only by red
versus green, so they stay readable under protanopia, deuteranopia and
tritanopia. Sources:

- ``HUE_CYCLE_4``: the neutral gray of ``NEUTRALS`` plus three Okabe–Ito colors
  (Okabe & Ito 2008, https://jfly.uni-koeln.de/color/).
- ``SENTIMENT_3``, ``LIKERT_5``: R's balanced diverging HCL palette
  ``hcl.colors(n, "Blue-Red 2", rev = TRUE)``: red and blue of equal luminance
  on each side of a light gray center.
- ``PRIORITY_5``: the neutral gray, then the four darker colors of
  ``hcl.colors(5, "OrRd", rev = TRUE)``, darker with priority.

R values are from R 4.6.1. Design rules: Zeileis, A. & Murrell, P. (2023),
"Coloring in R's Blind Spot", The R Journal,
https://doi.org/10.32614/RJ-2023-071 .
"""

from __future__ import annotations

# Rating (4 states): unrated → bad → okay → good
HUE_CYCLE_4 = [
    "#e2e8f0",  # slate-200 (unrated, same as NEUTRALS["fill"])
    "#d55e00",  # Okabe–Ito vermillion (bad)
    "#f0e442",  # Okabe–Ito yellow (okay)
    "#0072b2",  # Okabe–Ito blue (good)
]
"""Four states for a rating: unrated (gray), bad (vermillion), okay (yellow), good (blue)."""

# Sentiment (3 states): negative → neutral → positive (hcl.colors "Blue-Red 2")
SENTIMENT_3 = [
    "#d33f6a",  # raspberry red (negative)
    "#e2e2e2",  # light gray (neutral)
    "#4a6fe3",  # royal blue (positive)
]
"""Three states: negative (red), neutral (light gray), positive (blue)."""

# Priority levels (5 states): none → low → medium → high → critical
# (neutral gray, then hcl.colors "OrRd" without its lightest color)
PRIORITY_5 = [
    "#e2e8f0",  # slate-200 (none, same as NEUTRALS["fill"])
    "#ffd3a7",  # light orange (low)
    "#fe945c",  # orange (medium)
    "#dd3b24",  # red-orange (high)
    "#88002d",  # dark red (critical)
]
"""Five states, darker with priority: none (gray), then light orange to dark red."""

# Agreement scale (5 states): strongly disagree → disagree → neutral → agree → strongly agree
# (hcl.colors "Blue-Red 2")
LIKERT_5 = [
    "#d33f6a",  # raspberry red (strongly disagree)
    "#e495a5",  # pink (disagree)
    "#e2e2e2",  # light gray (neutral)
    "#9da8e2",  # light blue (agree)
    "#4a6fe3",  # royal blue (strongly agree)
]
"""Five agreement levels: red, pink, light gray, light blue, blue."""

__all__ = ["HUE_CYCLE_4", "SENTIMENT_3", "PRIORITY_5", "LIKERT_5"]
