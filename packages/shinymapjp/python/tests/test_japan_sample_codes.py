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

import re
from collections.abc import Callable

import pytest
from shinymap.outline import Outline, load_sample

from shinymapjp._municipalities import _load

pytestmark = pytest.mark.unit

Point = tuple[float, float]
Ring = list[Point]
_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def _rings(d: str) -> list[Ring]:
    rings = []
    for part in re.findall(r"M[^M]*", d):
        nums = [float(n) for n in _NUM.findall(part)]
        rings.append(list(zip(nums[0::2], nums[1::2], strict=True)))
    return rings


def _area_centroid(ring: Ring) -> tuple[float, Point]:
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1], strict=True):
        c = x0 * y1 - x1 * y0
        a, cx, cy = a + c, cx + (x0 + x1) * c, cy + (y0 + y1) * c
    if abs(a) < 1e-9:  # a degenerate sliver: its mean point
        return 0.0, (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    return abs(a) / 2, (cx / (3 * a), cy / (3 * a))


def _centroid(rings: list[Ring]) -> Point:
    parts = [_area_centroid(r) for r in rings]
    total = sum(a for a, _ in parts)
    return (sum(a * c[0] for a, c in parts) / total, sum(a * c[1] for a, c in parts) / total)


def _largest(rings: list[Ring]) -> Point:
    return max((_area_centroid(r) for r in rings), key=lambda ac: ac[0])[1]


def _terms(p: Point) -> list[float]:
    x, y = p
    return [1.0, x, y, x * x, x * y, y * y]


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [v] for row, v in zip(a, b, strict=True)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i], strict=True)]
    return [m[i][n] / m[i][i] for i in range(n)]


def _fit(src: list[Point], dst: list[Point]) -> Callable[[Point], Point]:
    """Least-squares quadratic map from ``src`` to ``dst``."""
    t = [_terms(p) for p in src]
    normal = [[sum(row[i] * row[j] for row in t) for j in range(6)] for i in range(6)]
    cx, cy = (
        _solve(
            normal, [sum(row[i] * q[k] for row, q in zip(t, dst, strict=True)) for i in range(6)]
        )
        for k in (0, 1)
    )

    def f(p: Point) -> Point:
        tp = _terms(p)
        return (
            sum(c * v for c, v in zip(cx, tp, strict=True)),
            sum(c * v for c, v in zip(cy, tp, strict=True)),
        )

    return f


def _inside(p: Point, ring: Ring) -> bool:
    x, y = p
    hit = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1], strict=True):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _segment_distance(p: Point, a: Point, b: Point) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = (
        0.0
        if length2 == 0
        else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    )
    return ((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2) ** 0.5


class _N03:
    """N03's prefectures (``prefectures(source="n03")``'s parts, all in place), in km."""

    def __init__(self) -> None:
        parts = Outline.from_dict(_load("prefectures.json"))
        self.part_rings = {
            pid: [r for e in parts.regions[pid] for r in _rings(e.d)]  # type: ignore[union-attr]
            for pid in parts.main_regions()
        }
        self.rings: dict[str, list[Ring]] = {}
        for pid, rings in self.part_rings.items():
            self.rings.setdefault(pid.split(":")[0], []).extend(rings)
        self._boxes = {
            code: [
                (
                    min(x for x, _ in r),
                    min(y for _, y in r),
                    max(x for x, _ in r),
                    max(y for _, y in r),
                    r,
                )
                for r in rings
            ]
            for code, rings in self.rings.items()
        }

    def distance(self, p: Point, code: str) -> float:
        """0 inside prefecture ``code``, else the distance to its nearest coast or border."""
        x, y = p
        for x0, y0, x1, y1, ring in self._boxes[code]:
            if x0 <= x <= x1 and y0 <= y <= y1 and _inside(p, ring):
                return 0.0
        best = float("inf")
        for x0, y0, x1, y1, ring in self._boxes[code]:
            if max(x0 - x, 0, x - x1) > best or max(y0 - y, 0, y - y1) > best:
                continue
            for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
                best = min(best, _segment_distance(p, a, b))
        return best

    def prefecture(self, p: Point) -> str:
        return min(self.rings, key=lambda code: self.distance(p, code))


def wrong_codes(sample: Outline) -> list[tuple[str, str]]:
    """``(code in the sample map, code N03 gives)`` for each ring whose codes differ."""
    n03 = _N03()
    regions = {
        rid: [_rings(e.d) for e in sample.regions[rid]]  # type: ignore[union-attr]
        for rid in sample.main_regions()
    }
    frame = [float(v) for v in _NUM.findall(sample.regions["_inset_frames"][0].d)]  # type: ignore[union-attr]
    fx0, fy0, fx1, fy1 = frame[0], frame[1], frame[4], frame[5]

    def in_inset(element: list[Ring]) -> bool:
        return all(fx0 <= x <= fx1 and fy0 <= y <= fy1 for r in element for x, y in r)

    control = [c for c in regions if c not in ("46", "47")]
    src = [_largest([r for el in regions[c] for r in el]) for c in control]
    dst = [_largest(n03.rings[c]) for c in control]
    to_n03, from_n03 = _fit(src, dst), _fit(dst, src)
    residual = max(
        ((to_n03(s)[0] - d[0]) ** 2 + (to_n03(s)[1] - d[1]) ** 2) ** 0.5
        for s, d in zip(src, dst, strict=True)
    )
    assert residual < 5, f"the fit is off by {residual:.1f} km"

    inset = [r for els in regions.values() for el in els if in_inset(el) for r in el]
    true_inset = n03.rings["47"] + n03.part_rings["46:奄美群島"]
    here, there = _centroid(inset), from_n03(_centroid(true_inset))
    shift = (here[0] - there[0], here[1] - there[1])

    wrong = []
    for rid, elements in regions.items():
        for element in elements:
            dx, dy = shift if in_inset(element) else (0.0, 0.0)
            for ring in element:
                x, y = _area_centroid(ring)[1]
                found = n03.prefecture(to_n03((x - dx, y - dy)))
                if found != rid:
                    wrong.append((rid, found))
    return wrong


def test_every_island_has_n03s_prefecture() -> None:
    assert wrong_codes(load_sample("japan")) == []
