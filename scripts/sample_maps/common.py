"""Steps every sample map shares: reading mapshaper's output, drawing frames, generic checks.

Nothing here depends on which map it is: each map's module (``world.py``, ``us_states.py``,
``japan.py``) decides its own frames and extra checks, so changing one map cannot change another.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from shinymap.outline import Outline
from shinymap.outline._regions import Regions
from shinymap.svg import Path as SvgPath

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT / "packages" / "shinymap" / "python" / "src" / "shinymap" / "outline" / "sample"
GENERATED_BY = "scripts/sample_maps/build.sh (mapshaper 0.8.13)"
NE = "https://naciscdn.org/naturalearth"
FRAMES = "_inset_frames"
FRAME_PADDING = 6.0  # SVG units around a relocated area

Box = tuple[float, float, float, float]


def box(outline: Outline, region_id: str) -> Box:
    bounds = element_boxes(outline, region_id)
    return (
        min(b[0] for b in bounds),
        min(b[1] for b in bounds),
        max(b[2] for b in bounds),
        max(b[3] for b in bounds),
    )


def element_boxes(outline: Outline, region_id: str) -> list[Box]:
    return [e.bounds() for e in outline.regions[region_id] if not isinstance(e, str)]


def intersects(a: Box, b: Box) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def contains(outer: Box, inner: Box) -> bool:
    return (
        outer[0] <= inner[0]
        and outer[1] <= inner[1]
        and inner[2] <= outer[2]
        and inner[3] <= outer[3]
    )


def frame_around(boxes: list[Box]) -> Box:
    """The frame around ``boxes``, with FRAME_PADDING on every side."""
    p = FRAME_PADDING
    return (
        min(b[0] for b in boxes) - p,
        min(b[1] for b in boxes) - p,
        max(b[2] for b in boxes) + p,
        max(b[3] for b in boxes) + p,
    )


def frame_boxes(outline: Outline) -> list[Box]:
    d = outline.regions[FRAMES][0].d  # type: ignore[union-attr]
    nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", d)]
    return [(nums[i], nums[i + 1], nums[i + 4], nums[i + 5]) for i in range(0, len(nums), 8)]


def add_frames(outline: Outline, frames: list[Box]) -> Outline:
    """Draw ``frames`` as the overlay FRAMES and widen the viewBox if one pokes out of it."""
    parts = [
        f"M {x0:.2f} {y0:.2f} {x1:.2f} {y0:.2f} {x1:.2f} {y1:.2f} {x0:.2f} {y1:.2f} Z"
        for x0, y0, x1, y1 in frames
    ]
    framed = Outline(
        regions=Regions({**outline.regions, FRAMES: [SvgPath(d=" ".join(parts))]}),  # type: ignore[arg-type]
        metadata=dict(outline.metadata),
    )
    framed = framed.set_overlays([FRAMES]).path_as_line(FRAMES)
    vx, vy, vw, vh = framed.viewbox()
    m = 2.0  # room for the frame's stroke
    x0 = min(vx, *(b[0] - m for b in frames))
    y0 = min(vy, *(b[1] - m for b in frames))
    x1 = max(vx + vw, *(b[2] + m for b in frames))
    y1 = max(vy + vh, *(b[3] + m for b in frames))
    return framed.update_metadata({"viewBox": f"{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}"})


def check_frame(name: str, outline: Outline, frame: Box, held: dict[str, list[Box]]) -> None:
    """``frame`` must contain every box in ``held`` (keyed by what it is, for the message).

    No element of any region may touch the frame unless it lies inside it and its region is a
    key of ``held`` (or ``"<region>:<part>"``, a part of one).
    """
    for what, boxes in held.items():
        if not any(contains(frame, b) for b in boxes):
            raise ValueError(f"{name}: inset frame {frame} does not contain {what!r}")
    regions = {what.split(":")[0] for what in held}
    for rid in outline.main_regions():
        for b in element_boxes(outline, rid):
            if intersects(frame, b) and not (rid in regions and contains(frame, b)):
                raise ValueError(f"{name}: inset frame {frame} overlaps the box of region {rid!r}")


def read(spec: dict, work: Path, ids: dict[str, str] | None = None) -> tuple[Outline, dict]:
    """mapshaper's ``<name>.svg`` and the names from ``<name>_names.csv``, by language.

    ``ids`` renames source ids in the names table (source id -> region id).
    """
    name = spec["name"]
    outline = Outline.from_svg(work / f"{name}.svg")
    with open(work / f"{name}_names.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = ids or {}
    names: dict[str, dict[str, str]] = {}
    for lang, column in spec["names"].items():
        names[lang] = {}
        for row in rows:
            rid = row[spec["id_column"]]
            names[lang][ids.get(rid, rid)] = row[column]
    return outline, names


def with_metadata(spec: dict, outline: Outline, names: dict) -> Outline:
    return outline.update_metadata(
        {
            "names": names,
            "source": spec["source"],
            "source_url": spec["source_url"],
            "license": "Public domain",
            "id_scheme": spec["id_scheme"],
            "generated_by": GENERATED_BY,
        }
    )


def validate(spec: dict, outline: Outline, frames: int) -> None:
    """The checks every sample map passes; ``frames`` is how many inset frames it has."""
    name = spec["name"]
    md = outline.metadata
    for key in ("names", "source", "source_url", "license", "id_scheme", "generated_by"):
        if not md.get(key):
            raise ValueError(f"{name}: metadata[{key!r}] missing")
    if md["license"] != "Public domain":
        raise ValueError(f"{name}: unexpected license {md['license']!r}")
    if md["id_scheme"] != spec["id_scheme"] or md["source"] != spec["source"]:
        raise ValueError(f"{name}: source/id_scheme differ from the build definition")

    if (FRAMES in outline.regions) != bool(frames):
        raise ValueError(f"{name}: {FRAMES} should {'be' if frames else 'not be'} present")
    if frames:
        if outline.overlay_ids() != [FRAMES] or FRAMES not in md.get("lines_as_path", []):
            raise ValueError(f"{name}: {FRAMES} must be an overlay marked with path_as_line")
        if len(frame_boxes(outline)) != frames:
            raise ValueError(f"{name}: expected {frames} frames, got {len(frame_boxes(outline))}")
    elif outline.overlay_ids():
        raise ValueError(f"{name}: unexpected overlay {outline.overlay_ids()}")

    ids = list(outline.main_regions())
    if len(ids) != spec["count"] or len(set(ids)) != len(ids):
        raise ValueError(f"{name}: expected {spec['count']} unique regions, got {len(ids)}")
    bad = [i for i in ids if not re.fullmatch(spec["id_pattern"], i)]
    if bad:
        raise ValueError(f"{name}: ids with the wrong shape: {bad}")
    for lang in spec["names"]:
        names = md["names"].get(lang)
        if not isinstance(names, dict):
            raise ValueError(f"{name}: names[{lang!r}] missing")
        missing = [i for i in ids if not names.get(i)]
        if missing or set(names) != set(ids):
            raise ValueError(f"{name}: names[{lang!r}] do not match region ids (missing {missing})")
    if set(md["names"]) != set(spec["names"]):
        raise ValueError(f"{name}: unexpected name languages {sorted(md['names'])}")
