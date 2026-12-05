"""Binary (two-state) color palettes for toggle selections.

These palettes define off/on states for Single/Multiple selection modes.

The values are Tailwind CSS colors (https://tailwindcss.com/docs/colors). They
follow Color Universal Design (CUD): the "on" color is much darker than the gray
"off", so the two states stay apart under protanopia, deuteranopia and
tritanopia.
"""

from __future__ import annotations

# Standard binary toggle: light gray → blue
BINARY_TOGGLE = [
    "#e5e7eb",  # gray-200 (off/unselected)
    "#3b82f6",  # blue-500 (on/selected)
]
"""Off and on: light gray, then blue."""

# Green variant: light gray → green
BINARY_GREEN = [
    "#e5e7eb",  # gray-200 (off)
    "#22c55e",  # green-500 (on)
]
"""Off and on: light gray, then green."""

# Red variant: light gray → red
BINARY_RED = [
    "#e5e7eb",  # gray-200 (off)
    "#ef4444",  # red-500 (on)
]
"""Off and on: light gray, then red."""

__all__ = ["BINARY_TOGGLE", "BINARY_GREEN", "BINARY_RED"]
