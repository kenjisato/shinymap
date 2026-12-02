"""SVG-related utility functions."""

from __future__ import annotations

import re

_PATH_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")

# Numbers each command takes per segment
_PATH_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def path_bb(path_d: str) -> tuple[float, float, float, float]:
    """Bounding box of SVG path data.

    Reads every path command, absolute (upper case) and relative (lower case),
    including ``H``/``V``, implicit repeats and ``Z``. Curves are bounded by their
    end and control points, which contain the curve; arcs by their end points.
    That is enough for a viewBox, which adds padding anyway.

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

        ```
    """
    xs: list[float] = []
    ys: list[float] = []
    x = y = start_x = start_y = 0.0
    command = ""
    args: list[float] = []

    def segment(cmd: str, nums: list[float]) -> None:
        nonlocal x, y, start_x, start_y
        rel = cmd.islower()
        up = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if up == "H":
            x = nums[0] + (x if rel else 0.0)
        elif up == "V":
            y = nums[0] + (y if rel else 0.0)
        elif up == "A":
            x, y = nums[5] + ox, nums[6] + oy
        else:  # M L T (one point), S Q (two), C (three): all inside the hull
            points = [(nums[i] + ox, nums[i + 1] + oy) for i in range(0, len(nums), 2)]
            for px, py in points[:-1]:
                xs.append(px)
                ys.append(py)
            x, y = points[-1]
            if up == "M":
                start_x, start_y = x, y
        xs.append(x)
        ys.append(y)

    def flush() -> None:
        nonlocal command
        if not command:
            return
        arity = _PATH_ARITY[command.upper()]
        if arity == 0:
            return
        for i in range(0, len(args) - arity + 1, arity):
            segment(command, args[i : i + arity])
            if command in "Mm":  # numbers after a moveto are lineto
                command = "l" if command == "m" else "L"

    for token in _PATH_TOKEN.findall(path_d):
        if token.isalpha():
            flush()
            command, args = token, []
            if token in "Zz":
                x, y = start_x, start_y
        else:
            args.append(float(token))
    flush()

    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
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
