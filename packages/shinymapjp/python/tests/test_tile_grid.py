"""Tests for tile_grid (spec 007)."""

from __future__ import annotations

import math

import pytest
from shinymap.outline import load_sample
from shinymap.svg import Polygon, Rect, Text

from shinymapjp import tile_grid

pytestmark = pytest.mark.unit

CODES = [f"{i:02d}" for i in range(1, 48)]

# Layout A, approved on #178 (column, row). Hexagon layout H uses the same table.
LAYOUT_A = {
    "01": (14, 1),
    "02": (13, 3),
    "03": (13, 4), "05": (12, 4),
    "04": (13, 5), "06": (12, 5),
    "07": (13, 6), "15": (12, 6), "16": (11, 6), "17": (10, 6),
    "08": (14, 7), "09": (13, 7), "10": (12, 7), "18": (9, 7), "20": (11, 7), "21": (10, 7),
    "11": (12, 8), "12": (14, 8), "13": (13, 8), "19": (11, 8), "23": (10, 8), "25": (9, 8),
    "26": (8, 8), "28": (7, 8), "31": (6, 8), "32": (5, 8),
    "14": (13, 9), "22": (11, 9), "24": (9, 9), "27": (7, 9), "29": (8, 9), "33": (6, 9),
    "34": (5, 9), "35": (4, 9),
    "30": (8, 10), "40": (2, 10), "41": (1, 10),
    "36": (6, 11), "37": (5, 11), "38": (4, 11), "42": (0, 11), "43": (1, 11), "44": (2, 11),
    "39": (5, 12), "45": (2, 12), "46": (1, 12),
    "47": (0, 14),
}  # fmt: skip

ISLANDS = {
    "Hokkaido": ["01"],
    "Honshu": [f"{i:02d}" for i in range(2, 36)],
    "Shikoku": ["36", "37", "38", "39"],
    "Kyushu": [f"{i:02d}" for i in range(40, 47)],
    "Okinawa": ["47"],
}
REGIONS = {
    "Hokkaido": ["01"],
    "Tohoku": ["02", "03", "04", "05", "06", "07"],
    "Kanto": ["08", "09", "10", "11", "12", "13", "14"],
    "Chubu": ["15", "16", "17", "18", "19", "20", "21", "22", "23"],
    "Kinki": ["24", "25", "26", "27", "28", "29", "30"],
    "Chugoku": ["31", "32", "33", "34", "35"],
    "Shikoku": ["36", "37", "38", "39"],
    "Kyushu-Okinawa": ["40", "41", "42", "43", "44", "45", "46"],  # Okinawa excepted
}


SHAPES = ["square", "hex"]


def touching(shape: str, col: int, row: int) -> set[tuple[int, int]]:
    """Cells that touch a cell at all: for squares corners count; hexagons touch only by edges."""
    if shape == "square":
        return {(col + dc, row + dr) for dc in (-1, 0, 1) for dr in (-1, 0, 1)} - {(col, row)}
    return sharing_an_edge(shape, col, row)


def sharing_an_edge(shape: str, col: int, row: int) -> set[tuple[int, int]]:
    if shape == "square":
        return {(col - 1, row), (col + 1, row), (col, row - 1), (col, row + 1)}
    # pointy-top hexagons, odd rows shifted half a cell right
    up_down = (0, 1) if row % 2 else (-1, 0)
    return {(col - 1, row), (col + 1, row)} | {
        (col + dc, row + dr) for dc in up_down for dr in (-1, 1)
    }


def connected(shape: str, codes: list[str]) -> bool:
    seen, stack = {codes[0]}, [codes[0]]
    while stack:
        near = sharing_an_edge(shape, *LAYOUT_A[stack.pop()])
        for code in codes:
            if code not in seen and LAYOUT_A[code] in near:
                seen.add(code)
                stack.append(code)
    return seen == set(codes)


def center(element) -> tuple[float, float]:
    x0, y0, x1, y1 = element.bounds()
    return (x0 + x1) / 2, (y0 + y1) / 2


def area(element) -> float:
    if isinstance(element, Rect):
        return float(element.width) * float(element.height)
    xy = [float(v) for v in element.points]
    pts = list(zip(xy[::2], xy[1::2], strict=True))
    return (
        abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))) / 2
    )


def cell(outline, code: str):
    (element,) = outline.regions[code]
    return element


def labels(outline) -> dict[str, str]:
    return {
        rid.removeprefix("_label_"): outline.regions[rid][0].text
        for rid in outline.annotation_ids()
    }


@pytest.mark.parametrize("shape", SHAPES)
def test_ids_match_the_japan_sample(shape):
    outline = tile_grid(shape)
    ids = [rid for rid in outline.regions if not rid.startswith("_")]
    assert ids == CODES
    assert set(ids) == set(load_sample("japan").main_regions()) - {"_inset_frames"}


@pytest.mark.parametrize("shape", SHAPES)
def test_cells_are_equal_and_do_not_overlap(shape):
    outline = tile_grid(shape)
    cells = [cell(outline, code) for code in CODES]
    assert all(isinstance(c, Rect if shape == "square" else Polygon) for c in cells)
    areas = [area(c) for c in cells]
    assert max(areas) == pytest.approx(min(areas), rel=1e-3)  # points are rounded to 0.01
    if shape == "square":
        boxes = [c.bounds() for c in cells]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1 :]:
                assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
    else:
        # regular hexagons narrower than the lattice spacing cannot overlap if every
        # two centers are at least one spacing apart
        width = max(c.bounds()[2] - c.bounds()[0] for c in cells)
        centers = [center(c) for c in cells]
        for i, a in enumerate(centers):
            for b in centers[i + 1 :]:
                assert math.dist(a, b) > width


@pytest.mark.parametrize("shape", SHAPES)
def test_positions_are_layout_a(shape):
    outline = tile_grid(shape)
    centers = {code: center(cell(outline, code)) for code in CODES}
    step = centers["13"][0] - centers["11"][0]  # same row, one column apart
    row_step = step if shape == "square" else step * math.sqrt(3) / 2
    shift = 0.0 if shape == "square" else 0.5
    x0, y0 = centers["42"]  # column 0, row 11 (odd)
    for code, (col, row) in LAYOUT_A.items():
        x = x0 + step * (col + shift * (row % 2) - shift)
        y = y0 + row_step * (row - 11)
        assert centers[code] == pytest.approx((x, y), abs=0.02), code


@pytest.mark.parametrize("shape", SHAPES)
def test_islands_do_not_touch(shape):
    for name, codes in ISLANDS.items():
        others = {LAYOUT_A[c] for n, cs in ISLANDS.items() if n != name for c in cs}
        for code in codes:
            near = touching(shape, *LAYOUT_A[code])
            assert not (near & others), f"{code} touches another island"


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("codes", ISLANDS.values(), ids=ISLANDS.keys())
def test_each_island_is_connected(shape, codes):
    assert connected(shape, codes)


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("codes", REGIONS.values(), ids=REGIONS.keys())
def test_each_region_is_connected(shape, codes):
    assert connected(shape, codes)


def test_names_match_the_japan_sample():
    names = tile_grid("square").metadata["names"]
    sample = load_sample("japan").metadata["names"]
    assert names == {"en": sample["en"], "ja": sample["ja"]}
    assert names["en"]["28"] == "Hyōgo"
    assert names["ja"]["13"] == "東京都"


@pytest.mark.parametrize("shape", SHAPES)
def test_metadata_records_source_and_license(shape):
    meta = tile_grid(shape).metadata
    assert meta["license"] == "MIT"
    assert meta["id_scheme"] == "JIS X 0401"
    assert meta["shape"] == shape
    assert "no survey data" in meta["source"]
    assert "viewBox" in meta


@pytest.mark.parametrize("shape", SHAPES)
def test_japanese_labels_by_default(shape):
    outline = tile_grid(shape)
    texts = labels(outline)
    assert sorted(texts) == CODES
    assert texts["13"] == "東京"
    assert texts["01"] == "北海道"
    assert texts["14"] == "神奈川"
    assert all(isinstance(outline.regions[f"_label_{c}"][0], Text) for c in CODES)


def test_english_labels_keep_macrons():
    texts = labels(tile_grid("square", labels="en"))
    assert texts["13"] == "Tokyo"
    assert texts["28"] == "Hyōgo"
    assert texts["44"] == "Ōita"


def test_no_labels():
    outline = tile_grid("square", labels=None)
    assert outline.annotation_ids() == []
    assert not [rid for rid in outline.regions if rid.startswith("_label_")]


@pytest.mark.parametrize("shape", SHAPES)
def test_label_sits_at_the_cell_center(shape):
    outline = tile_grid(shape)
    for code in CODES:
        label = outline.regions[f"_label_{code}"][0]
        assert (float(label.x), float(label.y)) == pytest.approx(
            center(cell(outline, code)), abs=0.02
        )


def test_unknown_shape_or_labels_is_an_error():
    with pytest.raises(ValueError, match="'square', 'hex'"):
        tile_grid("triangle")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="'ja', 'en', None"):
        tile_grid("square", labels="fr")  # type: ignore[arg-type]


def test_each_call_returns_a_new_outline():
    assert tile_grid("square") is not tile_grid("square")
