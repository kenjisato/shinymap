"""Japan's 47 prefectures as a tile grid (spec 007)."""

from __future__ import annotations

import csv
import math
from importlib import resources
from typing import Any, Literal, get_args

from shinymap.outline import Outline

Shape = Literal["square", "hex"]
Labels = Literal["ja", "en"]

CELL = 40.0  # cell size in viewBox units
GAP = 2.0  # space between neighboring cells
SOURCE = "shinymapjp tile grid: self-drawn from cell positions, no survey data"


def _table() -> list[dict[str, str]]:
    text = resources.files("shinymapjp").joinpath("data", "prefectures.csv").read_text("utf-8")
    return list(csv.DictReader(text.splitlines()))


def _font_size(texts: list[str]) -> float:
    """One font size for all labels, small enough for the longest to fit a cell.

    Widths are estimated: about 1 em per CJK character and 0.55 em per Latin letter.
    """
    width = max(sum(1.0 if ord(ch) > 0x2E80 else 0.55 for ch in t) for t in texts)
    return round(min(11.0, (CELL - 6) / width), 1)


def tile_grid(shape: Shape = "square", *, labels: Labels | None = "ja") -> Outline:
    """Japan's 47 prefectures as a tile grid: one equal cell per prefecture.

    Cells sit roughly where the prefectures are, and Hokkaido, Honshu, Shikoku, Kyushu
    and Okinawa are kept apart by empty cells, like the sea on a map. Every prefecture
    gets the same area, so small ones (Tokyo, Kagawa) are as visible and as easy to
    click as large ones.

    Region IDs are JIS X 0401 codes (`"01"` to `"47"`), the same as shinymap's `japan`
    sample map, so data keyed by code works on both. `outline.metadata["names"]` maps
    each ID to its name in `"en"` and `"ja"`, as in the sample map.

    The layout is drawn for shinymapjp from cell positions and uses no survey data;
    it is MIT licensed.

    Args:
        shape: `"square"` (default) or `"hex"`: pointy-top hexagons, the same
            positions as the squares with every other row shifted half a cell.
        labels: Text in each cell: `"ja"` (default) for short Japanese names
            (`東京`, `北海道`), `"en"` for English names (`Tokyo`, `Hyōgo`), or `None`
            for no labels. Labels are in the annotation layer, so a click on a label
            selects its cell.

    Returns:
        A new Outline on each call.

    Raises:
        ValueError: If `shape` or `labels` is not one of the values above.

    Examples:
        ```pycon
        >>> from shinymapjp import tile_grid
        >>> outline = tile_grid()
        >>> outline.metadata["names"]["ja"]["13"]
        '東京都'
        >>> outline.regions["_label_13"][0].text
        '東京'

        ```
    """
    shapes = get_args(Shape)
    if shape not in shapes:
        raise ValueError(f"Unknown shape {shape!r}. Valid values: 'square', 'hex'")
    if labels not in (*get_args(Labels), None):
        raise ValueError(f"Unknown labels {labels!r}. Valid values: 'ja', 'en', None")
    table = _table()
    min_col = min(int(r["col"]) for r in table)
    min_row = min(int(r["row"]) for r in table)
    max_col = max(int(r["col"]) for r in table)
    max_row = max(int(r["row"]) for r in table)

    key = "short_ja" if labels == "ja" else "name_en"
    font_size = _font_size([r[key] for r in table])
    data: dict[str, Any] = {}
    label_ids: list[str] = []
    hex_height = 2 * CELL / math.sqrt(3)  # pointy-top hexagon of width CELL
    for r in table:
        code = r["code"]
        col, row = int(r["col"]) - min_col, int(r["row"]) - min_row
        if shape == "square":
            cx, cy = (col + 0.5) * CELL, (row + 0.5) * CELL
            size = CELL - GAP
            element = {
                "type": "rect",
                "x": cx - size / 2,
                "y": cy - size / 2,
                "width": size,
                "height": size,
            }
        else:
            # Odd rows of the table (its own numbering, not shifted) move half a cell right.
            cx = (col + 0.5 + 0.5 * (int(r["row"]) % 2)) * CELL
            cy = row * 0.75 * hex_height + hex_height / 2
            radius = (CELL - GAP) / math.sqrt(3)  # circumradius for a width of CELL - GAP
            points = " ".join(
                f"{cx + radius * math.cos(math.radians(a)):.2f},"
                f"{cy + radius * math.sin(math.radians(a)):.2f}"
                for a in range(-90, 270, 60)
            )
            element = {"type": "polygon", "points": points}
        data[code] = [element]
        if labels is not None:
            label_id = f"_label_{code}"
            data[label_id] = [
                {
                    "type": "text",
                    "x": round(cx, 2),
                    "y": round(cy, 2),
                    "text": r[key],
                    "font_size": font_size,
                    "font_family": "sans-serif",
                    "text_anchor": "middle",
                    "dominant_baseline": "central",
                }
            ]
            label_ids.append(label_id)

    if shape == "square":
        width = (max_col - min_col + 1) * CELL
        height = (max_row - min_row + 1) * CELL
    else:
        width = (max_col - min_col + 1.5) * CELL
        height = (max_row - min_row) * 0.75 * hex_height + hex_height
    data["_metadata"] = {
        "viewBox": f"0 0 {width:.2f} {height:.2f}",
        "names": {
            "en": {r["code"]: r["name_en"] for r in table},
            "ja": {r["code"]: r["name_ja"] for r in table},
        },
        "source": SOURCE,
        "license": "MIT",
        "id_scheme": "JIS X 0401",
        "shape": shape,
    }
    outline = Outline.from_dict(data)
    return outline.move_layer("annotation", *label_ids) if label_ids else outline
