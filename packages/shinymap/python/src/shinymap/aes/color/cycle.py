"""Cycle mode color palettes for multi-state selection.

These palettes are designed for Cycle mode where clicks cycle through
a fixed number of states with wrapping (state → state+1 → ... → 0).

None of them tells states apart by red versus green alone, so they stay readable
under protanopia, deuteranopia and tritanopia. Sources:

- ``HUE_CYCLE_4``: the neutral gray of ``NEUTRALS`` plus three Okabe–Ito colors
  (Okabe & Ito 2008, https://jfly.uni-koeln.de/color/).
- ``SENTIMENT_3``, ``LIKERT_5``: ColorBrewer "RdBu" (3 and 5 classes), a
  red–blue diverging scheme marked colorblind safe.
- ``PRIORITY_5``: the neutral gray plus the four darker classes of ColorBrewer
  "OrRd" (5 classes), ordered by lightness.

ColorBrewer: Brewer, C. A., www.ColorBrewer.org (Apache License 2.0).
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

# Sentiment (3 states): negative → neutral → positive (ColorBrewer RdBu, 3 classes)
SENTIMENT_3 = [
    "#ef8a62",  # salmon (negative)
    "#f7f7f7",  # near white (neutral)
    "#67a9cf",  # light blue (positive)
]
"""Three states: negative (salmon), neutral (near white), positive (light blue)."""

# Priority levels (5 states): none → low → medium → high → critical
# (neutral gray, then ColorBrewer OrRd 5 classes without the lightest)
PRIORITY_5 = [
    "#e2e8f0",  # slate-200 (none)
    "#fdcc8a",  # light orange (low)
    "#fc8d59",  # orange (medium)
    "#e34a33",  # red-orange (high)
    "#b30000",  # dark red (critical)
]
"""Five states, darker with priority: none (gray), then light orange to dark red."""

# Agreement scale (5 states): strongly disagree → disagree → neutral → agree → strongly agree
# (ColorBrewer RdBu, 5 classes)
LIKERT_5 = [
    "#ca0020",  # dark red (strongly disagree)
    "#f4a582",  # salmon (disagree)
    "#f7f7f7",  # near white (neutral)
    "#92c5de",  # light blue (agree)
    "#0571b0",  # dark blue (strongly agree)
]
"""Five agreement levels: dark red, salmon, near white, light blue, dark blue."""

__all__ = ["HUE_CYCLE_4", "SENTIMENT_3", "PRIORITY_5", "LIKERT_5"]
