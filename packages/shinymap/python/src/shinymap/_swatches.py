"""Swatches: one sample per kind of region per state, drawn as a map draws it (#143)."""

from __future__ import annotations

import re
from html import escape
from typing import TYPE_CHECKING, Any

from .aes._core import ByGroup, IndexedAesthetic
from .mode import Count, Cycle, Display, ModeType, normalize_mode
from .outline import Outline

if TYPE_CHECKING:
    from .uicore._wash import AesParam, WashResult

# One region "r" of each kind, in a cell of CELL_W x CELL_H viewBox units
CELL_W, CELL_H = 60, 40
_SAMPLES = {
    "shape": Outline.from_dict(
        {"r": "M8 6 L52 6 L52 34 L8 34 Z", "_metadata": {"viewBox": f"0 0 {CELL_W} {CELL_H}"}}
    ),
    "line": Outline.from_dict(
        {
            "r": "M8 20 L52 20",
            "_metadata": {"viewBox": f"0 0 {CELL_W} {CELL_H}", "lines_as_path": ["r"]},
        }
    ),
    "text": Outline.from_dict(
        {
            "r": [
                {
                    "type": "text",
                    "x": 30,
                    "y": 27,
                    "text": "Aa",
                    "font_size": 20,
                    "text_anchor": "middle",
                }
            ],
            "_metadata": {"viewBox": f"0 0 {CELL_W} {CELL_H}"},
        }
    ),
}
HEAD_H, GROUP_H, GAP = 22, 18, 6

# A mouse pointer drawn over the hovered samples, its tip at (0, 0); it is part of
# the picture, not of the map, so no aes reaches it
_POINTER = "M0 0 L0 13 L3.5 10 L6 15.5 L8.2 14.5 L5.7 9.2 L10 9.2 Z"
_POINTER_AT = {"shape": (40, 24), "line": (40, 20), "text": (40, 24)}


def _indexed_length(aes: Any) -> int | None:
    """Number of entries of the mode's Indexed look (the longest list), if any."""
    entries = list(aes.values()) if isinstance(aes, ByGroup) else [aes]
    lengths = [
        len(v) if isinstance(v, list) else 1
        for entry in entries
        if isinstance(entry, IndexedAesthetic)
        for v in vars(entry).values()
        if v is not None
    ]
    return max(lengths) if lengths else None


def _columns(mode: Any) -> list[tuple[int, str]]:
    """The values the mode can take, as (value, label) columns."""
    if isinstance(mode, Cycle):
        return [(i, str(i)) for i in range(mode.n)]
    n = _indexed_length(getattr(mode, "aes", None))
    if isinstance(mode, Count):
        last = mode.max_count if isinstance(mode.max_count, int) else (n - 1 if n else 1)
        return [(i, str(i)) for i in range(last + 1)] + [(last + 1, f"≥ {last + 1}")]
    if isinstance(mode, Display):
        return [(i, str(i)) for i in range(n or 2)]
    return [(0, "not selected"), (1, "selected")]


class Swatches:
    """Samples of the look per kind of region (rows) and state (columns).

    Rows: shape, line and text, each under its heading, hovered (drawn with a
    mouse pointer) above not hovered. Columns: the values the mode can take. Each cell is drawn by
    ``StillLife``, so it matches what ``input_map`` and ``output_map`` draw.

    Make it with ``shinymap.swatches()`` or ``Wash(...).swatches()``. It displays in
    Jupyter and Quarto; ``to_svg()`` gives the SVG.
    """

    def __init__(self, wash: WashResult, mode: ModeType | Display, aes: AesParam) -> None:
        self._wash = wash
        self._mode = normalize_mode(mode) if isinstance(mode, str) else mode
        self._aes = aes

    def _cell(self, kind: str, value: int, hovered: bool) -> str:
        from ._stilllife import StillLife

        builder = self._wash.build(
            _SAMPLES[kind], mode=self._mode, aes=self._aes, value={"r": value}
        )
        return StillLife(builder, hovered="r" if hovered else None).to_svg() or ""

    def to_svg(self) -> str:
        """The swatches as an SVG string."""
        columns = _columns(self._mode)
        # Columns as wide as the widest label (about 6.5 units per character)
        col_w = max(CELL_W, *(round(6.5 * len(label)) + 8 for _, label in columns))
        width = len(columns) * (col_w + GAP) - GAP
        group_h = GROUP_H + 2 * (CELL_H + GAP)
        height = HEAD_H + len(_SAMPLES) * group_h
        font = 'font-family="sans-serif" font-size="11" fill="dimgray"'
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}">'
        ]
        for j, (_, label) in enumerate(columns):
            x = j * (col_w + GAP) + col_w / 2
            parts.append(f'<text x="{x}" y="14" text-anchor="middle" {font}>{escape(label)}</text>')
        for g, kind in enumerate(_SAMPLES):
            top = HEAD_H + g * group_h
            parts.append(
                f'<text x="0" y="{top + GROUP_H - 4}" font-weight="bold" {font}>{kind}</text>'
            )
            for i, hovered in enumerate((True, False)):
                y = top + GROUP_H + i * (CELL_H + GAP)
                for j, (value, _) in enumerate(columns):
                    x = j * (col_w + GAP) + (col_w - CELL_W) / 2
                    parts.append(self._placed_cell(kind, value, hovered, x, y))
                    if hovered:
                        tx, ty = _POINTER_AT[kind]
                        parts.append(
                            f'<path transform="translate({x + tx} {y + ty})" d="{_POINTER}" '
                            'fill="black" stroke="white" stroke-width="1" '
                            'stroke-linejoin="round"/>'
                        )
        parts.append("</svg>")
        return "".join(parts)

    def _placed_cell(self, kind: str, value: int, hovered: bool, x: float, y: float) -> str:
        """The cell's SVG, nested at (x, y) at its own size."""
        cell = re.sub(
            r'^<svg ([^>]*?)width="[^"]*" height="[^"]*"',
            lambda m: f"<svg {m.group(1)}",
            self._cell(kind, value, hovered),
        )
        return cell.replace(
            "<svg ", f'<svg x="{x}" y="{y}" width="{CELL_W}" height="{CELL_H}" ', 1
        )

    def _repr_svg_(self) -> str:
        return self.to_svg()
