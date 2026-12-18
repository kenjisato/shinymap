"""Maintainer-only: turn mapshaper's SVGs into the bundled sample outlines.

Run through ``build.sh`` (``make sample-maps``): ``python finish.py <work-dir>`` reads
``<name>.svg`` and ``<name>_names.csv`` there and writes
``src/shinymap/outline/sample/<name>.json``. ``validate()`` is also used by the tests on the
committed JSON, so it needs no network.
"""

from __future__ import annotations

import csv
import re
import sys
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
WORLD_RENAMES = {
    "ESH": "SAH",
    "PSE": "PSX",
    "SSD": "SDS",
    "XKX": "KOS",
}  # new -> Natural Earth

# name -> metadata, ID pattern, expected region count, insets: the ids each inset frame holds.
# An id "<region>:<part>" is a part of <region> that moves into the frame while the rest of the
# region stays; add_inset_frames() joins it to <region> as a second element after framing.
MAPS: dict[str, dict] = {
    "world": {
        "source": "Natural Earth 1:110m Admin 0 – Countries, v5.1.1",
        "source_url": f"{NE}/110m/cultural/ne_110m_admin_0_countries.zip",
        "id_scheme": "ISO 3166-1 alpha-3 (see NOTICE for exceptions)",
        "id_pattern": r"[A-Z]{3}",
        "count": 176,
        "insets": [],
        "names": {"en": "NAME"},
        "id_column": "ADM0_A3",
    },
    "us_states": {
        "source": "Natural Earth 1:50m Admin 1 – States, Provinces (with lakes), v5.1.1",
        "source_url": f"{NE}/50m/cultural/ne_50m_admin_1_states_provinces_lakes.zip",
        "id_scheme": "USPS",
        "id_pattern": r"[A-Z]{2}",
        "count": 51,
        "insets": [["AK"], ["HI"]],
        "names": {"en": "name"},
        "id_column": "postal",
    },
    "japan": {
        "source": "Natural Earth 1:10m Admin 1 – States, Provinces, v5.1.1",
        "source_url": f"{NE}/10m/cultural/ne_10m_admin_1_states_provinces.zip",
        "id_scheme": "JIS X 0401",
        "id_pattern": r"\d{2}",
        "count": 47,
        "insets": [["47", "46:amami"]],  # Okinawa and Kagoshima's Amami Islands (#251)
        "names": {"en": "name", "ja": "name_ja"},
        "id_column": "code",
    },
}

Box = tuple[float, float, float, float]


def _box(outline: Outline, region_id: str) -> Box:
    bounds = [e.bounds() for e in outline.regions[region_id] if not isinstance(e, str)]
    return (
        min(b[0] for b in bounds),
        min(b[1] for b in bounds),
        max(b[2] for b in bounds),
        max(b[3] for b in bounds),
    )


def _element_boxes(outline: Outline, region_id: str) -> list[Box]:
    return [e.bounds() for e in outline.regions[region_id] if not isinstance(e, str)]


def _intersects(a: Box, b: Box) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _contains(outer: Box, inner: Box) -> bool:
    return (
        outer[0] <= inner[0]
        and outer[1] <= inner[1]
        and inner[2] <= outer[2]
        and inner[3] <= outer[3]
    )


def _frame_boxes(outline: Outline) -> list[Box]:
    d = outline.regions[FRAMES][0].d  # type: ignore[union-attr]
    nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", d)]
    return [(nums[i], nums[i + 1], nums[i + 4], nums[i + 5]) for i in range(0, len(nums), 8)]


def _check_frames(name: str, outline: Outline) -> None:
    """Frame i belongs to ``MAPS[name]["insets"][i]`` (the frames are written in that order).

    Each frame must contain the box of each region it holds; for a part ``"<region>:<part>"``,
    the box of one of <region>'s elements. No element's box may touch a frame unless the
    element lies inside it and belongs to a region the frame holds.
    """
    insets = MAPS[name]["insets"]
    frames = _frame_boxes(outline)
    if len(frames) != len(insets):
        raise ValueError(f"{name}: expected {len(insets)} frames, got {len(frames)}")
    for members, frame in zip(insets, frames, strict=True):
        held = {m.split(":")[0] for m in members}
        for member in members:
            rid = member.split(":")[0]
            boxes = [_box(outline, rid)] if rid == member else _element_boxes(outline, rid)
            if not any(_contains(frame, b) for b in boxes):
                raise ValueError(f"{name}: inset frame {frame} does not contain {member!r}")
        for rid in outline.main_regions():
            for b in _element_boxes(outline, rid):
                if _intersects(frame, b) and not (rid in held and _contains(frame, b)):
                    raise ValueError(
                        f"{name}: inset frame {frame} overlaps the box of region {rid!r}"
                    )


def add_inset_frames(name: str, outline: Outline) -> Outline:
    """Draw a frame around each inset's ids, then join the parts ``"<region>:<part>"``."""
    insets = MAPS[name]["insets"]
    if not insets:
        return outline
    p = FRAME_PADDING
    parts = []
    boxes = []
    for members in insets:
        member_boxes = [_box(outline, rid) for rid in members]
        x0 = min(b[0] for b in member_boxes) - p
        y0 = min(b[1] for b in member_boxes) - p
        x1 = max(b[2] for b in member_boxes) + p
        y1 = max(b[3] for b in member_boxes) + p
        boxes.append((x0, y0, x1, y1))
        parts.append(f"M {x0:.2f} {y0:.2f} {x1:.2f} {y0:.2f} {x1:.2f} {y1:.2f} {x0:.2f} {y1:.2f} Z")
    # Join each part to its region, keeping the region order.
    regions: dict = {}
    for rid, elements in outline.regions.items():
        if ":" not in rid:
            regions[rid] = list(elements)
    for rid, elements in outline.regions.items():
        if ":" in rid:
            regions[rid.split(":")[0]].extend(elements)
    framed = Outline(
        regions=Regions({**regions, FRAMES: [SvgPath(d=" ".join(parts))]}),
        metadata=dict(outline.metadata),
    )
    framed = framed.set_overlays([FRAMES]).path_as_line(FRAMES)
    # Widen the viewBox if a frame (plus its stroke) pokes out of it.
    vx, vy, vw, vh = framed.viewbox()
    m = 2.0
    x0 = min(vx, *(b[0] - m for b in boxes))
    y0 = min(vy, *(b[1] - m for b in boxes))
    x1 = max(vx + vw, *(b[2] + m for b in boxes))
    y1 = max(vy + vh, *(b[3] + m for b in boxes))
    framed = framed.update_metadata({"viewBox": f"{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}"})
    _check_frames(name, framed)
    return framed


def validate(name: str, outline: Outline) -> None:
    """Fail loudly if ``outline`` does not match data-model.md for sample map ``name``."""
    spec = MAPS[name]
    md = outline.metadata
    for key in (
        "names",
        "source",
        "source_url",
        "license",
        "id_scheme",
        "generated_by",
    ):
        if not md.get(key):
            raise ValueError(f"{name}: metadata[{key!r}] missing")
    if md["license"] != "Public domain":
        raise ValueError(f"{name}: unexpected license {md['license']!r}")
    if md["id_scheme"] != spec["id_scheme"] or md["source"] != spec["source"]:
        raise ValueError(f"{name}: source/id_scheme differ from the build definition")

    has_frames = bool(spec["insets"])
    if (FRAMES in outline.regions) != has_frames:
        raise ValueError(f"{name}: {FRAMES} should {'be' if has_frames else 'not be'} present")
    if has_frames:
        if outline.overlay_ids() != [FRAMES] or FRAMES not in md.get("lines_as_path", []):
            raise ValueError(f"{name}: {FRAMES} must be an overlay marked with path_as_line")
        _check_frames(name, outline)
    elif outline.overlay_ids():
        raise ValueError(f"{name}: unexpected overlay {outline.overlay_ids()}")

    ids = list(outline.main_regions())
    if len(ids) != spec["count"] or len(set(ids)) != len(ids):
        raise ValueError(f"{name}: expected {spec['count']} unique regions, got {len(ids)}")
    bad = [i for i in ids if not re.fullmatch(spec["id_pattern"], i)]
    if bad:
        raise ValueError(f"{name}: ids with the wrong shape: {bad}")
    if name == "japan" and sorted(ids) != [f"{i:02d}" for i in range(1, 48)]:
        raise ValueError("japan: ids must be exactly '01'..'47'")
    if name == "world":
        for new in WORLD_RENAMES:
            if new not in ids:
                raise ValueError(f"world: renamed id {new!r} missing")
        for old in WORLD_RENAMES.values():
            if old in ids:
                raise ValueError(f"world: id {old!r} should have been renamed")
    for lang in spec["names"]:
        names = md["names"].get(lang)
        if not isinstance(names, dict):
            raise ValueError(f"{name}: names[{lang!r}] missing")
        missing = [i for i in ids if not names.get(i)]
        if missing or set(names) != set(ids):
            raise ValueError(f"{name}: names[{lang!r}] do not match region ids (missing {missing})")
    if set(md["names"]) != set(spec["names"]):
        raise ValueError(f"{name}: unexpected name languages {sorted(md['names'])}")


def build(name: str, work: Path) -> Outline:
    spec = MAPS[name]
    outline = Outline.from_svg(work / f"{name}.svg")
    if name == "world":
        outline = outline.relabel(WORLD_RENAMES)
    with open(work / f"{name}_names.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    to_ne = {old: new for new, old in WORLD_RENAMES.items()}  # Natural Earth code -> ours
    names = {}
    for lang, column in spec["names"].items():
        names[lang] = {}
        for row in rows:
            rid = row[spec["id_column"]]
            if name == "world":
                rid = to_ne.get(rid, rid)
            names[lang][rid] = row[column]
    outline = outline.update_metadata(
        {
            "names": names,
            "source": spec["source"],
            "source_url": spec["source_url"],
            "license": "Public domain",
            "id_scheme": spec["id_scheme"],
            "generated_by": GENERATED_BY,
        }
    )
    outline = add_inset_frames(name, outline)
    validate(name, outline)
    return outline


def main(work: Path) -> None:
    for name in MAPS:
        outline = build(name, work)
        out = SAMPLE_DIR / f"{name}.json"
        outline.to_json(out)
        validate(name, Outline.from_json(out))  # what is on disk is what gets validated
        print(f"{name}: {len(outline.main_regions())} regions, {out.stat().st_size} bytes")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
