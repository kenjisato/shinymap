"""Helpers shared by the Express test apps (imported by them, not run as apps)."""

import itertools

# Render functions the guard fixtures saw, in the order the app file ran
seen: list[object] = []

_colors = itertools.cycle(["orange", "teal", "plum", "tomato", "gold", "navy"])


def next_color() -> str:
    """A different color on each run of the app file that calls it."""
    return next(_colors)
