"""Color scale utilities for mapping data to colors.

These functions create color mappings from data values, used primarily
with output_map for data visualization.
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Hashable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Literal

from .neutral import NEUTRALS
from .qualitative import QUALITATIVE
from .sequential import SEQUENTIAL_BLUE


def lerp_hex(start: str, end: str, t: float) -> str:
    """Interpolate between two hex colors.

    Args:
        start: Starting hex color (e.g., "#ff0000")
        end: Ending hex color (e.g., "#00ff00")
        t: Interpolation factor, clamped to [0, 1]

    Returns:
        Interpolated hex color

    Examples:
        ```pycon
        >>> from shinymap.aes.color import lerp_hex
        >>> lerp_hex("#000000", "#ffffff", 0.5)
        '#7f7f7f'

        ```
    """
    t = max(0.0, min(1.0, t))
    s_rgb = tuple(int(start[i : i + 2], 16) for i in (1, 3, 5))
    e_rgb = tuple(int(end[i : i + 2], 16) for i in (1, 3, 5))
    mix = tuple(int(s + (e - s) * t) for s, e in zip(s_rgb, e_rgb, strict=True))
    return f"#{mix[0]:02x}{mix[1]:02x}{mix[2]:02x}"


def _along(palette: list[str] | tuple[str, ...], t: float) -> str:
    """The color at ``t`` (0 to 1) along a palette, blending neighboring entries."""
    t = max(0.0, min(1.0, t))
    palette_pos = t * (len(palette) - 1)
    lower_idx = int(palette_pos)
    upper_idx = min(lower_idx + 1, len(palette) - 1)
    return lerp_hex(palette[lower_idx], palette[upper_idx], palette_pos - lower_idx)


def _missing(value: object) -> bool:
    """No value: ``None`` or NaN. The data scales leave such a region in neutral.

    NaN is checked through ``float()``, as ``math.isnan`` does, so it also covers
    numbers that are not ``numbers.Real``, such as ``Decimal("NaN")``.
    """
    if value is None:
        return True
    try:
        return math.isnan(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):  # a name, or a value float() refuses
        return False


@dataclass(frozen=True)
class _Scale:
    """What made a scale's colors, kept for ``Legend`` (#124).

    ``colors``: the palette (``low, mid, high`` for a diverging scale).
    ``vmin``/``vmax``: the values at the ends of the palette (for a diverging
    scale, at the ends of the parts in use). ``categories``: category and color,
    in the order the colors were assigned. ``neutral_used``: whether some region
    got ``neutral`` because it had no value or category. It is left out of ``==``,
    so one scale call split over several ``fill_color=`` calls is still one scale.
    """

    kind: Literal["sequential", "continuous", "diverging", "qualitative"]
    colors: tuple[str, ...]
    neutral: str = ""  # none for scale_sequential: counts have no "no data"
    neutral_used: bool = field(default=False, compare=False)
    vmin: float = 0.0
    vmax: float = 0.0
    midpoint: float = 0.0
    categories: tuple[tuple[Any, str], ...] = ()

    @property
    def flat_color(self) -> str:
        """The color every value takes when the range has zero width.

        The value the scale is built around keeps its color however narrow the
        range: count 0 takes the first palette color (``scale_sequential``), the
        midpoint the middle color (``scale_diverging``). Equal values in
        ``scale_continuous`` have nothing to compare with and take the last
        palette color. The map and its legend both use this color.
        """
        if self.kind == "sequential":
            return self.colors[0]
        if self.kind == "diverging":
            return self.colors[1]
        return self.colors[-1]


class _ScaleColors(dict[str, str]):
    """A ``scale_*`` result: region ID to color, as a plain dict, plus its scale."""

    def __init__(self, fills: dict[str, str], scale: _Scale) -> None:
        super().__init__(fills)
        self.scale = scale


def scale_sequential(
    counts: Mapping[str, int],
    region_ids: list[str],
    palette: list[str] = SEQUENTIAL_BLUE,
    max_count: int | None = None,
) -> dict[str, str]:
    """Color counts (clicks, tallies) along a sequential palette.

    Count 0 is ``palette[0]`` and ``max_count`` is ``palette[-1]``. A region
    missing from ``counts`` counts as 0 (as ``value_counts()`` leaves out
    zeros), so every region gets a palette color and there is no "no data"
    color. For data that can be unknown, use ``scale_continuous``.

    Args:
        counts: Mapping of region_id to count
        region_ids: All region IDs to include
        palette: Color palette to use (default:
            ``shinymap.aes.color.SEQUENTIAL_BLUE``)
        max_count: Fixed maximum for scaling. If None, uses dynamic max from counts.
                   For interactive visualizations, use a fixed value to prevent
                   other regions from changing color when one region is clicked.

    Returns:
        A dict of region ID to hex color that also remembers its scale: pass it
        as it is to ``Map(fill_color=)`` and ``Legend()`` shows the scale. A dict
        made from it (``dict(...)``, ``|``, a comprehension) loses the scale.

    Examples:
        ```pycon
        >>> from shinymap.aes.color import scale_sequential
        >>> fills = scale_sequential({"a": 0, "b": 3}, ["a", "b", "c"], max_count=3)
        >>> fills["a"], fills["b"], fills["c"]  # "c" has no count: counted as 0
        ('#f9f9f9', '#00366c', '#f9f9f9')

        ```
    """
    # Determine the maximum count for scaling
    if max_count is None:
        # Dynamic: use the actual maximum from current counts
        max_count = max(counts.values(), default=0)

    if max_count <= 0:
        # Every count is 0: the color of count 0, as the legend shows it
        scale = _Scale("sequential", tuple(palette))
        return _ScaleColors({region_id: scale.flat_color for region_id in region_ids}, scale)

    fills = {}
    for region_id in region_ids:
        count = counts.get(region_id, 0)
        # Use continuous color interpolation for smooth visual feedback
        # Interpolate between palette colors based on count
        if count == 0:
            fills[region_id] = palette[0]
        elif count >= max_count:
            fills[region_id] = palette[-1]
        else:
            fills[region_id] = _along(palette, count / max_count)

    return _ScaleColors(fills, _Scale("sequential", tuple(palette), vmax=float(max_count)))


def scale_continuous(
    values: Mapping[str, float | None],
    region_ids: list[str],
    palette: list[str] = SEQUENTIAL_BLUE,
    neutral_color: str = NEUTRALS["fill"],
    vmin: float | None = None,
    vmax: float | None = None,
) -> dict[str, str]:
    """Color data values (populations, ratios, ...) along a sequential palette.

    For data rather than click counts: values may be floats, the range is set
    by ``vmin`` / ``vmax`` (values outside are clamped), and regions without a
    value (missing, ``None`` or NaN) get ``neutral_color``, so "no data" stays
    distinguishable from the lowest value. For counts from a Count input, use
    ``scale_sequential``, which treats a missing region as zero.

    Args:
        values: Mapping of region_id to a number (int, float, numpy scalars).
        region_ids: All region IDs to include.
        palette: Color palette to use (default:
            ``shinymap.aes.color.SEQUENTIAL_BLUE``).
        neutral_color: Color for regions without a value.
        vmin: Value mapped to ``palette[0]``. Default: the minimum value.
        vmax: Value mapped to ``palette[-1]``. Default: the maximum value.

    Returns:
        A dict of region ID to hex color that also remembers its scale: pass it
        as it is to ``Map(fill_color=)`` and ``Legend()`` shows the scale. A dict
        made from it (``dict(...)``, ``|``, a comprehension) loses the scale.

    Examples:
        ```pycon
        >>> from shinymap.aes.color import scale_continuous
        >>> fills = scale_continuous({"a": 1.5, "b": 4.5}, ["a", "b", "c"])
        >>> fills["a"], fills["b"], fills["c"]
        ('#f9f9f9', '#00366c', '#e2e8f0')

        ```
    """
    present: dict[str, float] = {}
    for region_id, value in values.items():
        if value is not None and not _missing(value):
            present[region_id] = float(value)

    if vmin is None:
        vmin = min(present.values(), default=0.0)
    if vmax is None:
        vmax = max(present.values(), default=0.0)

    fills = {}
    for region_id in region_ids:
        if region_id not in present:
            fills[region_id] = neutral_color
            continue
        if vmax <= vmin:
            t = 1.0 if present[region_id] >= vmax else 0.0
        else:
            t = (present[region_id] - vmin) / (vmax - vmin)
        fills[region_id] = _along(palette, t)
    return _ScaleColors(
        fills,
        _Scale(
            "continuous",
            tuple(palette),
            neutral_color,
            neutral_used=any(r not in present for r in region_ids),
            vmin=float(vmin),
            vmax=float(vmax),
        ),
    )


def scale_diverging(
    values: Mapping[str, float | None],
    region_ids: list[str],
    low_color: str = "#ef4444",  # red
    mid_color: str = "#f3f4f6",  # gray
    high_color: str = "#3b82f6",  # blue
    midpoint: float = 0.0,
) -> dict[str, str]:
    """Create a diverging color scale (red-white-blue style).

    Regions without a value (missing, ``None`` or NaN) get the same "no data"
    color as ``scale_continuous`` (``NEUTRALS["fill"]``), not ``mid_color``.

    Args:
        values: Mapping of region_id to numeric value
        region_ids: All region IDs to include
        low_color: Color for low values
        mid_color: Color for midpoint value
        high_color: Color for high values
        midpoint: Value that maps to mid_color

    Returns:
        A dict of region ID to hex color that also remembers its scale: pass it
        as it is to ``Map(fill_color=)`` and ``Legend()`` shows the scale. A dict
        made from it (``dict(...)``, ``|``, a comprehension) loses the scale.

    Examples:
        ```pycon
        >>> from shinymap.aes.color import scale_diverging
        >>> scale_diverging({"a": -1, "b": 0, "c": 2}, ["a", "b", "c"])
        {'a': '#ef4444', 'b': '#f3f4f6', 'c': '#3b82f6'}

        ```
    """
    no_data_color = NEUTRALS["fill"]
    fills = {}
    present = {r: float(v) for r, v in values.items() if v is not None and not _missing(v)}
    val_list = list(present.values())
    colors = (low_color, mid_color, high_color)
    if not val_list:
        return _ScaleColors(
            {region_id: no_data_color for region_id in region_ids},
            _Scale(
                "diverging",
                colors,
                no_data_color,
                neutral_used=bool(region_ids),
                vmin=midpoint,
                vmax=midpoint,
                midpoint=midpoint,
            ),
        )

    min_val, max_val = min(val_list), max(val_list)

    for region_id in region_ids:
        value = present.get(region_id)
        if value is None:
            fills[region_id] = no_data_color
        elif value == midpoint:
            # The midpoint keeps the middle color, also when no value is below it
            fills[region_id] = mid_color
        elif value < midpoint:
            # Interpolate from low_color to mid_color
            t = (value - min_val) / (midpoint - min_val)
            fills[region_id] = lerp_hex(low_color, mid_color, t)
        else:
            # Interpolate from mid_color to high_color
            t = (value - midpoint) / (max_val - midpoint)
            fills[region_id] = lerp_hex(mid_color, high_color, t)

    return _ScaleColors(
        fills,
        _Scale(
            "diverging",
            colors,
            no_data_color,
            neutral_used=any(r not in present for r in region_ids),
            vmin=float(min(min_val, midpoint)),
            vmax=float(max(max_val, midpoint)),
            midpoint=float(midpoint),
        ),
    )


def scale_qualitative(
    categories: Mapping[str, Hashable | None],
    region_ids: list[str],
    palette: list[str] = QUALITATIVE,
    neutral_color: str = NEUTRALS["fill"],
) -> dict[str, str]:
    """Create a qualitative color scale for categorical data.

    Categories are names or numbers (class codes such as 1, 2, 3), not a mix of
    both. Colors go to the categories in sorted order: names alphabetically,
    numbers by value. Regions without a category (missing, ``None`` or NaN) get
    ``neutral_color``.

    Args:
        categories: Mapping of region_id to category name or number (or None)
        region_ids: All region IDs to include
        palette: Color palette to use (cycles if more categories than colors)
        neutral_color: Color for regions with no category

    Returns:
        A dict of region ID to hex color that also remembers its scale: pass it
        as it is to ``Map(fill_color=)`` and ``Legend()`` shows the scale. A dict
        made from it (``dict(...)``, ``|``, a comprehension) loses the scale.

    Examples:
        ```pycon
        >>> from shinymap.aes.color import scale_qualitative
        >>> scale_qualitative({"a": "north", "b": "south", "c": "north"}, ["a", "b", "c"])
        {'a': '#e69f00', 'b': '#56b4e9', 'c': '#e69f00'}

        ```
    """
    present = {r: c for r, c in categories.items() if not _missing(c)}
    found = set(present.values())
    if not (
        all(isinstance(c, str) for c in found)
        or all(isinstance(c, numbers.Real | Decimal) for c in found)
    ):
        kinds = sorted({type(c).__name__ for c in found})
        raise ValueError(
            "scale_qualitative() needs categories that are all names (str) or all "
            f"numbers, got a mix: {', '.join(kinds)}. Turn them into one kind first."
        )
    unique_cats = sorted(found)  # type: ignore[type-var]
    cat_colors = {cat: palette[i % len(palette)] for i, cat in enumerate(unique_cats)}

    fills = {}
    for region_id in region_ids:
        cat = present.get(region_id)
        if cat is None:
            fills[region_id] = neutral_color
        else:
            fills[region_id] = cat_colors[cat]

    return _ScaleColors(
        fills,
        _Scale(
            "qualitative",
            tuple(palette),
            neutral_color,
            neutral_used=any(r not in present for r in region_ids),
            categories=tuple(cat_colors.items()),
        ),
    )


__all__ = [
    "lerp_hex",
    "scale_sequential",
    "scale_continuous",
    "scale_diverging",
    "scale_qualitative",
]
