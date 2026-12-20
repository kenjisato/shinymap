"""Every island of shinymap's `japan` sample map carries the prefecture N03 gives it (#251).

Natural Earth codes some islands with the wrong prefecture (the Amami Islands as Okinawa,
Nagashima as Kumamoto); `scripts/sample_maps/build.sh` recodes them. This test compares each
ring of each element with N03's prefectures, so a data update cannot bring an error back.

The two maps use different projections and units. A quadratic fit from the sample map's
coordinates to N03's, on the centroids of each prefecture's largest ring (all but Kagoshima and
Okinawa, which have parts in the inset), maps a point to N03 within a few km. The inset (the
elements inside `_inset_frames`, Okinawa and the Amami Islands) is moved by one shift, found by
matching its centroid with that of Okinawa and the Amami Islands in N03.
"""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest
from shapely import MultiPolygon, Point, Polygon
from shinymap.outline import Outline, load_sample

from shinymapjp._municipalities import _load

pytestmark = pytest.mark.unit

# The strict path parser of the N03 build script (absolute M/Z only), as test_municipality_data.
_spec = importlib.util.spec_from_file_location(
    "municipalities_finish",
    Path(__file__).resolve().parents[4] / "scripts" / "municipalities" / "finish.py",
)
assert _spec is not None and _spec.loader is not None
_finish = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_finish)
_rings = _finish._rings


def _polygons(outline: Outline, rid: str) -> list[Polygon]:
    return [Polygon(r) for e in outline.regions[rid] for r in _rings(e.d)]  # type: ignore[union-attr]


def _centroid(polygon: Polygon) -> Point:
    """The centroid, or for a sliver with no area the mean of its points."""
    return polygon.centroid if polygon.area > 0 else polygon.exterior.centroid


def _terms(points: np.ndarray) -> np.ndarray:
    x, y = points[:, 0], points[:, 1]
    return np.column_stack([np.ones_like(x), x, y, x * x, x * y, y * y])


def _fit(src: np.ndarray, dst: np.ndarray) -> Callable[[np.ndarray], np.ndarray]:
    """Least-squares quadratic map from ``src`` to ``dst`` (rows of x, y)."""
    coef, *_ = np.linalg.lstsq(_terms(src), dst, rcond=None)
    return lambda points: _terms(points) @ coef


def wrong_codes(sample: Outline) -> list[tuple[str, str]]:
    """``(code in the sample map, code N03 gives)`` for each ring whose codes differ."""
    parts = Outline.from_dict(_load("prefectures.json"))  # prefectures(source="n03"), in place
    n03: dict[str, list[Polygon]] = {}
    for pid in parts.main_regions():
        n03.setdefault(pid.split(":")[0], []).extend(_polygons(parts, pid))
    n03_shapes = {code: MultiPolygon(polys) for code, polys in n03.items()}
    regions = {
        rid: [[Polygon(r) for r in _rings(e.d)] for e in sample.regions[rid]]  # type: ignore[union-attr]
        for rid in sample.main_regions()
    }
    frame = Polygon(_rings(sample.regions["_inset_frames"][0].d)[0])  # type: ignore[union-attr]

    def in_inset(element: list[Polygon]) -> bool:
        return all(frame.covers(p) for p in element)

    def largest(polys: list[Polygon]) -> tuple[float, float]:
        c = max(polys, key=lambda p: p.area).centroid
        return (c.x, c.y)

    control = [c for c in regions if c not in ("46", "47")]
    src = np.array([largest([p for el in regions[c] for p in el]) for c in control])
    dst = np.array([largest(n03[c]) for c in control])
    to_n03, from_n03 = _fit(src, dst), _fit(dst, src)
    residual = np.hypot(*(to_n03(src) - dst).T).max()
    assert residual < 5, f"the fit is off by {residual:.1f} km"

    inset = MultiPolygon([p for els in regions.values() for el in els if in_inset(el) for p in el])
    true_inset = MultiPolygon(n03["47"] + _polygons(parts, "46:奄美群島"))
    here = np.array(inset.centroid.coords)
    shift = here - from_n03(np.array(true_inset.centroid.coords))

    wrong = []
    for rid, elements in regions.items():
        for element in elements:
            for polygon in element:
                xy = np.array(_centroid(polygon).coords)
                point = Point(to_n03(xy - shift if in_inset(element) else xy)[0])
                found = min(n03_shapes, key=lambda code: n03_shapes[code].distance(point))
                if found != rid:
                    wrong.append((rid, found))
    return wrong


def test_every_island_has_n03s_prefecture() -> None:
    assert wrong_codes(load_sample("japan")) == []
