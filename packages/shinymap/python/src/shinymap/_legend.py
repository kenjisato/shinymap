"""Legend: a key drawn beside the map (#124).

The legend becomes ordinary regions of the drawing, squares (``Rect``) and labels
(``Text``) in the ``annotation`` layer, placed in an area added to the map's
viewBox, each with its own aes entry. Both renderers already draw those, on top
and not clickable, so the legend needs nothing of its own in the browser.
"""

from __future__ import annotations

import dataclasses
import math
import numbers
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Literal

from .aes._core import BaseAesthetic, ByGroup, ByState
from .aes.color.scale import _along, _Scale, _ScaleColors, lerp_hex
from .outline._regions import Regions
from .svg import Rect, Text

if TYPE_CHECKING:
    from .outline import Outline

PREFIX = "_legend"

# Sizes in units of u = max(viewBox width, height) / _UNITS (plan decision 6)
_UNITS = 25
_GAP = 0.25  # between entries, and between a square and its label
_FONT = 0.7
_TITLE_FONT = 0.8
_MARGIN = 1.0  # between the map and the legend
_PAD = 0.5  # after the legend, at the edge of the drawing
_STRIP = 7  # squares in a value strip
_END_ROOM = 0.15  # default ticks keep this share of the strip clear of its ends
_NO_DATA = "no data"


class Legend:
    """A key beside the map: a square for each color, with its label.

    Pass it as ``legend=`` to ``output_map``, ``Map`` or ``Wash.build``. The
    drawing grows on one side, and the legend sits there, outside the map, so
    it never covers a region, an inset or a frame. Its squares are drawn the
    way the map draws a region of that color, and its size follows the map's,
    so it looks the same on any map.

    Give it the colors you colored the map with, the result of a ``scale_*``
    function; the legend reads the palette, range and categories from them:

    - ``scale_continuous``, ``scale_sequential``: a strip of the palette, low at
      the bottom (on the left with ``side="bottom"``), with the values at its
      ends and a few round values between.
    - ``scale_diverging``: the same strip from the low color through the middle
      color to the high color, with the midpoint labeled.
    - ``scale_qualitative``: one square per category, in the order the colors
      were given.

    When some region has no value or category, a separate "no data" square
    shows its color.

    Args:
        colors: The colors the map is colored with, from a ``scale_*`` function.
        title: A line above the legend.
        labels: Your own labels. For a strip, ``{value: text}``: the labels go
            at those values in place of the default ones, for example
            ``{6: "1M", 7: "10M"}`` when the colors come from the log of the
            values. For categories, ``{category: text}``: a name to show for a
            category.
        no_data: Show the "no data" square when some region has no value.
        side: Where the legend goes: ``"right"`` of the map, or ``"bottom"``.

    Raises:
        ValueError: If ``colors`` is not the result of a ``scale_*`` function,
            ``labels`` does not fit the colors, or ``side`` is neither
            ``"right"`` nor ``"bottom"``.

    Examples:
        ```pycon
        >>> from shinymap import Legend, Map, Outline, StillLife
        >>> from shinymap.aes.color import scale_continuous
        >>> outline = Outline.from_dict({
        ...     "a": "M 0 0 L 10 0 L 10 10 Z",
        ...     "b": "M 0 0 L 0 10 L 10 10 Z",
        ... })
        >>> colors = scale_continuous({"a": 1.5, "b": 4.5}, ["a", "b"])
        >>> pic = StillLife(Map(outline, fill_color=colors, legend=Legend(colors, title="Rate")))
        >>> pic.aes("_legend_box_0")["fill_color"] == colors["b"]  # top square: the highest
        True

        ```
    """

    def __init__(
        self,
        colors: Mapping[str, str] | None = None,
        *,
        title: str | None = None,
        labels: Mapping[Any, str] | Sequence[str] | None = None,
        no_data: bool = True,
        side: Literal["right", "bottom"] = "right",
    ) -> None:
        if side not in ("right", "bottom"):
            raise ValueError(f'Legend(side=) is "right" or "bottom", got {side!r}.')
        if colors is not None and not isinstance(colors, _ScaleColors):
            raise ValueError(
                "Legend(colors) takes the colors made by a scale_* function "
                "(scale_continuous, scale_sequential, scale_diverging, scale_qualitative), "
                "which remember their palette and range: colors = scale_continuous(...), "
                "then Map(fill_color=colors, legend=Legend(colors))."
            )
        if colors is not None and labels is not None:
            _check_labels(colors.scale, labels)
        self.colors = colors
        self.title = title
        self.labels = labels
        self.no_data = no_data
        self.side = side

    def __repr__(self) -> str:
        source = f"{self.colors.scale.kind} scale" if self.colors is not None else "mode"
        return f"Legend({source}, side={self.side!r})"


def _check_labels(scale: _Scale, labels: Any) -> None:
    """Raise ValueError when ``labels`` does not fit the scale."""
    if scale.kind == "qualitative":
        if not isinstance(labels, Mapping) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in labels.items()
        ):
            raise ValueError(
                "Legend(labels=) for categories is a dict from category to the text to "
                'show, e.g. {"A": "Party A"}.'
            )
        known = {c for c, _ in scale.categories}
        unknown = [k for k in labels if k not in known]
        if unknown:
            raise ValueError(
                f"Legend(labels=) names categories the colors do not have: "
                f"{', '.join(repr(k) for k in unknown)}. The categories are "
                f"{', '.join(repr(c) for c, _ in scale.categories)}."
            )
        return
    if not isinstance(labels, Mapping) or not all(
        isinstance(k, numbers.Real) and not isinstance(k, bool) and isinstance(v, str)
        for k, v in labels.items()
    ):
        raise ValueError(
            "Legend(labels=) for a value scale is a dict from value to the text to show, "
            'e.g. {0: "none", 100: "all"}.'
        )
    lo, hi = scale.vmin, scale.vmax
    outside = [k for k in labels if not lo <= float(k) <= hi]
    if outside:
        raise ValueError(
            f"Legend(labels=) has values outside the colors' range {_fmt(lo, 6)} to "
            f"{_fmt(hi, 6)}: {', '.join(repr(k) for k in outside)}."
        )


# -- What the legend shows ---------------------------------------------------


@dataclass
class _Strip:
    """A strip of colors, low to high, with labels at positions 0..1 along it."""

    colors: list[str]
    ticks: list[tuple[float, str]]


@dataclass
class _Items:
    """Separate squares, each with a label."""

    entries: list[tuple[str, str]]


def _strip(scale: _Scale, labels: Mapping[float, str] | None) -> _Strip:
    lo, hi, mid = scale.vmin, scale.vmax, scale.midpoint
    if scale.kind == "diverging":
        low, middle, high = scale.colors
        has_low, has_high = lo < mid, hi > mid

        def position(v: float) -> float:
            if has_low and has_high:
                return (
                    0.5 * (v - lo) / (mid - lo) if v <= mid else 0.5 + 0.5 * (v - mid) / (hi - mid)
                )
            if has_high:
                return (v - mid) / (hi - mid)
            return (v - lo) / (mid - lo) if has_low else 0.5

        def color(t: float) -> str:
            if has_low and has_high:
                return (
                    lerp_hex(low, middle, t / 0.5)
                    if t <= 0.5
                    else lerp_hex(middle, high, (t - 0.5) / 0.5)
                )
            if has_high:
                return lerp_hex(middle, high, t)
            return lerp_hex(low, middle, t) if has_low else middle

        default = sorted({lo, mid, hi})
        decimals = _decimals_for(default)
        default_ticks = [(v, _fmt(v, decimals)) for v in default]
        n = _STRIP if (has_low or has_high) else 1
    else:

        def position(v: float) -> float:
            return (v - lo) / (hi - lo) if hi > lo else 0.5

        def color(t: float) -> str:
            return _along(scale.colors, t) if hi > lo else scale.colors[-1]

        values, decimals = _nice_ticks(lo, hi)
        default_ticks = [(v, _fmt(v, decimals)) for v in values]
        n = _STRIP if hi > lo else 1

    ticks = (
        [(float(v), text) for v, text in labels.items()] if labels is not None else default_ticks
    )
    colors = [color(i / (n - 1)) for i in range(n)] if n > 1 else [color(0.5)]
    return _Strip(colors, sorted((position(v), text) for v, text in ticks))


def _nice_ticks(lo: float, hi: float) -> tuple[list[float], int]:
    """Both ends and up to 3 round values between (1, 2, 2.5 or 5 x 10^k), and decimals."""
    if hi <= lo:
        return [hi], _decimals_for([hi])
    span = hi - lo
    k = math.floor(math.log10(span)) - 2
    while True:
        for m in (1, 2, 2.5, 5):
            step = m * 10.0**k
            first = math.floor(lo / step) + 1
            inner = [
                i * step
                for i in range(first, math.ceil(hi / step))
                if lo + _END_ROOM * span <= i * step <= hi - _END_ROOM * span
            ]
            if len(inner) <= 3:
                decimals = max(0, -math.floor(math.log10(step)) + (1 if m == 2.5 else 0))
                return [lo, *inner, hi], decimals
        k += 1


def _decimals_for(values: Sequence[float]) -> int:
    """Decimals that show each value as given, up to 6."""
    for d in range(7):
        if all(abs(round(v, d) - v) < 1e-9 * max(1.0, abs(v)) for v in values):
            return d
    return 6


def _fmt(value: float, decimals: int) -> str:
    text = f"{value:,.{decimals}f}"
    return text[1:] if text.startswith("-") and float(text.replace(",", "")) == 0 else text


def _content(legend: Legend) -> tuple[_Strip | _Items, str | None]:
    """The strip or the squares the legend shows, and the "no data" color if shown."""
    if legend.colors is None:
        raise ValueError(
            "Legend() without colors draws the values of an input map's mode; "
            "give it the colors of a scale_* function: Legend(colors)."
        )
    scale = legend.colors.scale
    no_data = scale.neutral if legend.no_data and scale.neutral_used else None
    if scale.kind == "qualitative":
        names: Mapping[str, str] = legend.labels if isinstance(legend.labels, Mapping) else {}
        entries = [(color, names.get(cat, cat)) for cat, color in scale.categories]
        return _Items(entries), no_data
    labels = legend.labels if isinstance(legend.labels, Mapping) else None
    return _strip(scale, labels), no_data


# -- Layout ------------------------------------------------------------------


def _text_width(text: str, font: float) -> float:
    """Estimated width: Python has no font metrics (0.6 em Latin, 1 em CJK)."""
    return sum(font * (1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.6) for ch in text)


class _Drawing:
    """Legend regions in local coordinates, top left at (0, 0)."""

    def __init__(self, u: float) -> None:
        self.u = u
        self.boxes: list[tuple[str, float, float]] = []  # color, x, y
        self.texts: list[tuple[str, float, float, str, bool]] = []  # text, x, y, anchor, title
        self.width = 0.0
        self.height = 0.0
        self.left = 0.0  # a centered label may start left of the squares

    def box(self, color: str, x: float, y: float) -> None:
        self.boxes.append((color, x, y))
        self.width = max(self.width, x + self.u)
        self.height = max(self.height, y + self.u)

    def text(
        self, text: str, x: float, y: float, anchor: str = "start", title: bool = False
    ) -> None:
        font = (_TITLE_FONT if title else _FONT) * self.u
        w = _text_width(text, font)
        left = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        self.texts.append((text, x, y, anchor, title))
        self.width = max(self.width, left + w)
        self.height = max(self.height, y + font / 2)
        self.left = min(self.left, left)


def _draw(legend: Legend, u: float, map_width: float) -> _Drawing:
    content, no_data = _content(legend)
    d = _Drawing(u)
    gap, font = _GAP * u, _FONT * u
    y = 0.0
    if legend.title:
        d.text(legend.title, 0, _TITLE_FONT * u / 2, title=True)
        y = _TITLE_FONT * u + gap
    if legend.side == "right":
        if isinstance(content, _Strip):
            n = len(content.colors)
            for i, color in enumerate(reversed(content.colors)):  # high on top
                d.box(color, 0, y + i * u)
            for t, text in reversed(content.ticks):  # in reading order, top first
                d.text(text, u + gap, y + u / 2 + (1 - t) * (n - 1) * u)
            y += n * u + 2 * gap
            entries = [(no_data, _NO_DATA)] if no_data else []
        else:
            entries = content.entries + ([(no_data, _NO_DATA)] if no_data else [])
        for color, text in entries:
            d.box(color, 0, y)
            d.text(text, u + gap, y + u / 2)
            y += u + gap
        return d

    # bottom: a row, wrapped at the map's width
    x = 0.0
    if isinstance(content, _Strip):
        n = len(content.colors)
        half = max([_text_width(text, font) / 2 for _, text in content.ticks] + [0.0])
        x0 = max(0.0, half - u / 2)
        for i, color in enumerate(content.colors):  # low on the left
            d.box(color, x0 + i * u, y)
        for t, text in content.ticks:
            d.text(text, x0 + u / 2 + t * (n - 1) * u, y + u + gap + font / 2, anchor="middle")
        x = max(d.width, x0 + n * u) + 4 * gap
        entries = [(no_data, _NO_DATA)] if no_data else []
    else:
        entries = content.entries + ([(no_data, _NO_DATA)] if no_data else [])
    row_h = u + gap + (font if isinstance(content, _Strip) else 0.0)
    for color, text in entries:
        w = u + gap + _text_width(text, font) + 4 * gap
        if x > 0 and x + w - 4 * gap > max(map_width, d.width):
            x, y = 0.0, y + row_h
            row_h = u + gap
        d.box(color, x, y)
        d.text(text, x + u + gap, y + u / 2)
        x += w
    return d


def _parse_view_box(view_box: Any) -> tuple[float, float, float, float]:
    if isinstance(view_box, str):
        x, y, w, h = (float(v) for v in view_box.replace(",", " ").split())
        return x, y, w, h
    x, y, w, h = view_box
    return float(x), float(y), float(w), float(h)


def _r(v: float) -> float:
    return round(v, 3)


def apply_legend(
    legend: Legend, outline: Outline, view_box: Any, resolved_aes: ByGroup
) -> tuple[Outline, tuple[float, float, float, float], ByGroup]:
    """The outline, viewBox and aes with the legend added beside the map.

    Called after the map's names were checked (#169) and its aes resolved, so
    the legend's regions are never mistaken for the author's.
    """
    from .outline import Outline

    taken = [r for r in outline.regions if r.startswith(PREFIX)]
    if taken:
        raise ValueError(
            f"The outline has regions whose IDs start with {PREFIX!r}, which the legend "
            f"uses: {', '.join(repr(r) for r in taken[:5])}. Rename them, e.g. with "
            "outline.relabel(...)."
        )
    vx, vy, vw, vh = _parse_view_box(view_box if view_box is not None else outline.viewbox())
    u = max(vw, vh) / _UNITS
    d = _draw(legend, u, vw)
    left = d.left
    lw, lh = d.width - left, d.height
    margin, pad = _MARGIN * u, _PAD * u
    if legend.side == "right":
        ox = vx + vw + margin - left
        oy = vy + (vh - lh) / 2
        top, bottom = min(vy, oy - pad), max(vy + vh, oy + lh + pad)
        new_vb = (vx, top, vw + margin + lw + pad, bottom - top)
    else:
        ox = vx + max(0.0, (vw - lw) / 2) - left
        oy = vy + vh + margin
        new_vb = (vx, vy, max(vw, lw + pad), vh + margin + lh + pad)

    shape_entry = resolved_aes.get("__shape", resolved_aes.get("__all"))
    text_entry = resolved_aes.get("__text", shape_entry)
    shape_base = shape_entry.base if isinstance(shape_entry, ByState) else None
    text_base = text_entry.base if isinstance(text_entry, ByState) else None
    assert isinstance(shape_base, BaseAesthetic) and isinstance(text_base, BaseAesthetic)

    regions: dict[str, list[Any]] = {}
    entries: dict[str, ByState] = {}
    for i, (color, x, y) in enumerate(d.boxes):
        rid = f"{PREFIX}_box_{i}"
        regions[rid] = [Rect(x=_r(ox + x), y=_r(oy + y), width=_r(u), height=_r(u))]
        look = dataclasses.replace(shape_base, fill_color=color)  # type: ignore[call-arg]
        entries[rid] = ByState(base=look, select=None, hover=None)
    labels = 0
    for text, x, y, anchor, title in d.texts:
        rid = f"{PREFIX}_title" if title else f"{PREFIX}_label_{labels}"
        labels += 0 if title else 1
        regions[rid] = [
            Text(
                x=_r(ox + x),
                y=_r(oy + y),
                text=text,
                font_size=_r((_TITLE_FONT if title else _FONT) * u),
                text_anchor=anchor,  # type: ignore[arg-type]
                dominant_baseline="central",  # type: ignore[arg-type]
                font_weight="bold" if title else None,  # type: ignore[arg-type]
            )
        ]
        entries[rid] = ByState(base=text_base, select=None, hover=None)

    new_outline = Outline(
        regions=Regions({**outline.regions, **regions}),
        metadata={**outline.metadata, "annotation": [*outline.annotation_ids(), *regions]},
    )
    new_aes = ByGroup(**{**dict(resolved_aes.items()), **entries})
    return new_outline, tuple(_r(v) for v in new_vb), new_aes  # type: ignore[return-value]


__all__ = ["Legend"]
