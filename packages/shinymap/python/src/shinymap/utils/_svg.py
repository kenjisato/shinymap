"""SVG-related utility functions."""

from __future__ import annotations

import math
import re
from collections.abc import Iterator

_NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_FLAG = re.compile(r"[01]")  # arc flags may be written without separators: "1010"
_SEPARATOR = re.compile(r"[\s,]*")

# Numbers each command takes per segment
_PATH_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def _path_segments(d: str) -> Iterator[tuple[str, list[float]]]:
    """Yield (command, numbers) per segment, reading SVG path data as a browser does.

    Numbers after a moveto are linetos. Reading stops at the first error (an unknown
    character, a missing number, data not starting with a moveto), which is where a
    browser stops drawing.
    """
    pos, command = 0, ""
    while True:
        pos = _SEPARATOR.match(d, pos).end()  # type: ignore[union-attr]
        if pos >= len(d):
            return
        char = d[pos]
        if char.upper() in _PATH_ARITY:
            if not command and char not in "Mm":
                return
            command, pos = char, pos + 1
            if char in "Zz":
                yield char, []
            continue
        if not command or command in "Zz":
            return
        numbers: list[float] = []
        for i in range(_PATH_ARITY[command.upper()]):
            pos = _SEPARATOR.match(d, pos).end()  # type: ignore[union-attr]
            token = (_FLAG if command in "Aa" and i in (3, 4) else _NUMBER).match(d, pos)
            if token is None:
                return
            numbers.append(float(token.group()))
            pos = token.end()
        yield command, numbers
        if command in "Mm":
            command = "l" if command == "m" else "L"


def _bezier_extremes(p: tuple[float, ...]) -> list[float]:
    """Coordinates of a Bezier's end points and its extremes on one axis.

    ``p`` holds 3 (quadratic) or 4 (cubic) control coordinates. The extremes are
    where the derivative is zero for 0 < t < 1.
    """
    if len(p) == 3:
        p0, p1, p2 = p
        denom = p0 - 2 * p1 + p2
        ts = [(p0 - p1) / denom] if denom else []

        def at(t: float) -> float:
            return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
    else:
        p0, p1, p2, p3 = p
        a = -p0 + 3 * p1 - 3 * p2 + p3
        b = 2 * (p0 - 2 * p1 + p2)
        c = p1 - p0
        if abs(a) < 1e-12:
            ts = [-c / b] if b else []
        else:
            disc = b * b - 4 * a * c
            ts = [(-b + sign * math.sqrt(disc)) / (2 * a) for sign in (1, -1)] if disc >= 0 else []

        def at(t: float) -> float:
            u = 1 - t
            return u**3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t**3 * p3

    return [p[0], p[-1]] + [at(t) for t in ts if 0 < t < 1]


def _arc_points(
    x1: float,
    y1: float,
    rx: float,
    ry: float,
    phi_deg: float,
    large: bool,
    sweep: bool,
    x2: float,
    y2: float,
) -> list[tuple[float, float]]:
    """End points of an elliptical arc and its axis extremes within the sweep.

    Follows the endpoint-to-center conversion of the SVG specification (F.6.5),
    including scaling radii that are too small to reach the end point.
    """
    rx, ry = abs(rx), abs(ry)
    if rx == 0 or ry == 0:  # a straight line (SVG spec F.6.6)
        return [(x1, y1), (x2, y2)]
    phi = math.radians(phi_deg)
    cos_p, sin_p = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p = cos_p * dx + sin_p * dy
    y1p = -sin_p * dx + cos_p * dy
    # Scale radii too small to reach the end point. rx * sqrt(lambda) is written
    # with ratios so that tiny radii do not underflow when squared.
    ratio = ry / rx
    scaled_rx = math.hypot(x1p, y1p / ratio)
    if scaled_rx > rx:
        rx, ry = scaled_rx, scaled_rx * ratio
    # Center (SVG spec F.6.5), in units of the radii to keep the numbers moderate
    ux, uy = x1p / rx, y1p / ry
    den = ux * ux + uy * uy
    if den == 0:  # same end points: path_bb omits such arcs before getting here
        return [(x1, y1), (x2, y2)]
    coef = math.sqrt(max(0.0, (1 - den) / den)) * (-1 if large == sweep else 1)
    cxp, cyp = coef * rx * uy, -coef * ry * ux
    cx = cos_p * cxp - sin_p * cyp + (x1 + x2) / 2
    cy = sin_p * cxp + cos_p * cyp + (y1 + y2) / 2

    theta1 = math.atan2((y1p - cyp) / ry, (x1p - cxp) / rx)
    delta = math.atan2((-y1p - cyp) / ry, (-x1p - cxp) / rx) - theta1
    if sweep and delta < 0:
        delta += 2 * math.pi
    elif not sweep and delta > 0:
        delta -= 2 * math.pi

    def inside(theta: float) -> bool:
        d = (theta - theta1) % (2 * math.pi) if delta >= 0 else (theta1 - theta) % (2 * math.pi)
        return d <= abs(delta)

    def point(theta: float) -> tuple[float, float]:
        c, s_ = math.cos(theta), math.sin(theta)
        return (cx + rx * cos_p * c - ry * sin_p * s_, cy + rx * sin_p * c + ry * cos_p * s_)

    tx = math.atan2(-ry * sin_p, rx * cos_p)  # dx/dtheta = 0
    ty = math.atan2(ry * cos_p, rx * sin_p)  # dy/dtheta = 0
    candidates = [tx, tx + math.pi, ty, ty + math.pi]
    return [(x1, y1), (x2, y2)] + [point(t) for t in candidates if inside(t)]


def path_bb(path_d: str) -> tuple[float, float, float, float]:
    """Exact bounding box of SVG path data.

    Reads every path command, absolute (upper case) and relative (lower case),
    including ``H``/``V``, implicit repeats, ``Z``, the reflected control points of
    ``S``/``T``, and arcs (endpoint-to-center conversion of the SVG specification).
    Curves and arcs contribute their extremes, not their control points. Like a
    browser, it reads up to the first error (an unknown character or a missing
    number) and bounds what comes before it.

    Args:
        path_d: SVG path data string (e.g., "M 10 20 L 30 40 Z")

    Returns:
        Tuple of (min_x, min_y, max_x, max_y)

    Examples:
        ```pycon
        >>> path_bb("M 0 0 L 100 0 L 100 100 Z")
        (0.0, 0.0, 100.0, 100.0)
        >>> path_bb("M12 0 h10 v10 h-10 Z")
        (12.0, 0.0, 22.0, 10.0)
        >>> path_bb("M0 5 A5 5 0 0 1 10 5 A5 5 0 0 1 0 5")  # a circle
        (0.0, 0.0, 10.0, 10.0)

        ```
    """
    xs: list[float] = []
    ys: list[float] = []
    # A moveto draws nothing: its point counts only if no segment is drawn at all
    moves: list[tuple[float, float]] = []
    x = y = start_x = start_y = 0.0
    # Last control point of a C/S or Q/T, for the reflection in S/T
    last_cubic: tuple[float, float] | None = None
    last_quad: tuple[float, float] | None = None

    def segment(cmd: str, n: list[float]) -> None:
        nonlocal x, y, start_x, start_y, last_cubic, last_quad
        up = cmd.upper()
        ox, oy = (x, y) if cmd.islower() else (0.0, 0.0)
        cubic = quad = None
        if up == "M":
            x, y = n[0] + ox, n[1] + oy
            start_x, start_y = x, y
            moves.append((x, y))
            last_cubic = last_quad = None
            return
        if up == "A" and (n[5] + ox, n[6] + oy) == (x, y):
            last_cubic = last_quad = None  # omitted: same end points (SVG spec F.6.2)
            return
        xs.append(x)  # the segment's start point
        ys.append(y)
        if up == "H":
            x = n[0] + ox
        elif up == "V":
            y = n[0] + oy
        elif up == "L":
            x, y = n[0] + ox, n[1] + oy
        elif up in "CS":
            if up == "C":
                c1 = (n[0] + ox, n[1] + oy)
                rest = n[2:]
            else:
                c1 = (2 * x - last_cubic[0], 2 * y - last_cubic[1]) if last_cubic else (x, y)
                rest = n
            c2 = (rest[0] + ox, rest[1] + oy)
            end = (rest[2] + ox, rest[3] + oy)
            xs.extend(_bezier_extremes((x, c1[0], c2[0], end[0])))
            ys.extend(_bezier_extremes((y, c1[1], c2[1], end[1])))
            (x, y), cubic = end, c2
        elif up in "QT":
            if up == "Q":
                c = (n[0] + ox, n[1] + oy)
                end = (n[2] + ox, n[3] + oy)
            else:
                c = (2 * x - last_quad[0], 2 * y - last_quad[1]) if last_quad else (x, y)
                end = (n[0] + ox, n[1] + oy)
            xs.extend(_bezier_extremes((x, c[0], end[0])))
            ys.extend(_bezier_extremes((y, c[1], end[1])))
            (x, y), quad = end, c
        elif up == "A":
            end = (n[5] + ox, n[6] + oy)
            for px, py in _arc_points(x, y, n[0], n[1], n[2], bool(n[3]), bool(n[4]), *end):
                xs.append(px)
                ys.append(py)
            x, y = end
        last_cubic, last_quad = cubic, quad
        xs.append(x)
        ys.append(y)

    for command, numbers in _path_segments(path_d):
        if command in "Zz":
            x, y = start_x, start_y
            last_cubic = last_quad = None
        else:
            segment(command, numbers)

    if not xs:
        if not moves:
            return (0.0, 0.0, 0.0, 0.0)
        xs, ys = [m[0] for m in moves], [m[1] for m in moves]
    return (min(xs), min(ys), max(xs), max(ys))


def strip_unit(value: str) -> float | None:
    """Strip SVG unit suffix and parse value as float.

    Args:
        value: SVG dimension string (e.g., "100", "100px", "50pt")

    Returns:
        Parsed float value, or None if parsing fails

    Examples:
        ```pycon
        >>> strip_unit("100")
        100.0
        >>> strip_unit("100px")
        100.0
        >>> strip_unit("50.5pt")
        50.5
        >>> strip_unit("invalid") is None
        True

        ```
    """
    # Remove common SVG units and try to parse as float
    # Note: This doesn't convert units (e.g., pt to px) - just strips them
    value = value.strip()
    for unit in ["px", "pt", "mm", "cm", "in", "pc", "em", "rem", "%"]:
        if value.endswith(unit):
            value = value[: -len(unit)].strip()
            break

    try:
        return float(value)
    except ValueError:
        return None
