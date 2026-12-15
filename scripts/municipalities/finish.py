"""Maintainer-only: split mapshaper's Japan SVG into shinymapjp's municipality outlines.

Run through ``build.sh`` (``make municipalities``): ``python finish.py <work-dir>`` reads
``japan.svg`` and ``japan_names.csv`` there and writes ``data/municipalities/<PP>.json``
(true positions, every prefecture), ``<PP>_inset.json`` (Tokyo, Kagoshima, Okinawa),
``13_inset_list.json`` (Tokyo's insets in a map of several prefectures),
``<PP>_wholes.json`` (whole designated cities and 特別区部), ``index.csv``, and the
prefecture parts ``prefectures*.json`` (spec 012). The validators are also used by the
tests on the committed JSON, so they need no network. ``python finish.py --groups-json``
prints the island groups for ``build.sh``. Specs and plans: ``specs/010-municipalities/``,
``specs/012-n03-prefectures/``.
"""

from __future__ import annotations

import csv
import dataclasses
import json
import re
import sys
from pathlib import Path

from shinymap.outline import Outline, load_sample
from shinymap.outline._regions import Regions
from shinymap.svg import Path as SvgPath

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = (
    ROOT / "packages" / "shinymapjp" / "python" / "src" / "shinymapjp" / "data" / "municipalities"
)
FRAMES = "_inset_frames"

SOURCE = "国土数値情報（行政区域データ） 2026年版"
SOURCE_URL = "https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html"
CREDIT = (
    f"「国土数値情報（行政区域データ）」（国土交通省）（{SOURCE_URL}）をもとに shinymapjp 作成"
    "（2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）"
)
METADATA = {
    "source": SOURCE,
    "source_url": SOURCE_URL,
    "edition": "2026-01-01",
    "license": "CC BY 4.0",
    "credit": CREDIT,
    "id_scheme": "地方公共団体コード (5 digits, no check digit)",
    "generated_by": "scripts/municipalities/build.sh (mapshaper 0.8.13)",
}

# Wholes (plan decision 11): build.sh's PARENT name -> code and name as e-Stat gives them
# (checked 2026-12-15). Codes follow no pattern (27140 堺市), so they are listed.
PARENTS = {
    "札幌市": "01100", "仙台市": "04100", "さいたま市": "11100", "千葉市": "12100",
    "特別区部": "13100", "横浜市": "14100", "川崎市": "14130", "相模原市": "14150",
    "新潟市": "15100", "静岡市": "22100", "浜松市": "22130", "名古屋市": "23100",
    "京都市": "26100", "大阪市": "27100", "堺市": "27140", "神戸市": "28100",
    "岡山市": "33100", "広島市": "34100", "北九州市": "40100", "福岡市": "40130",
    "熊本市": "43100",
}  # fmt: skip

# Distant island groups (plan decision 4). Coordinates are km in the shared projection.
ISLAND_GROUPS: dict[str, dict[str, list[str]]] = {
    "13": {
        "伊豆諸島": "13361 13362 13363 13364 13381 13382 13401 13402".split(),
        "小笠原諸島": ["13421"],
    },
    "46": {
        "奄美群島": (
            "46222 46523 46524 46525 46527 46529 46530 46531 46532 46533 46534 46535".split()
        ),
    },
    "47": {
        "先島諸島": "47207 47214 47375 47381 47382".split(),
        "大東諸島": "47357 47358".split(),
    },
}

# Inset placement per group: scale, then the group's top-left corner at (x, y).
INSETS: dict[str, dict[str, tuple[float, float, float]]] = {
    "13": {"伊豆諸島": (0.5, 1724.0, 1128.0), "小笠原諸島": (0.35, 1768.0, 1128.0)},
    "46": {"奄美群島": (1.0, 782.0, 1748.0)},
    "47": {"先島諸島": (1.0, 137.0, 1985.0), "大東諸島": (1.0, 595.0, 2000.0)},
}
# In a map of several prefectures only Tokyo's groups move, south of the Boso Peninsula, since
# beside Tokyo they lie over Chiba; Kagoshima's and Okinawa's stay in place (plan decision 4).
INSETS_IN_A_LIST = {"13": {"伊豆諸島": (0.5, 1724.0, 1245.0), "小笠原諸島": (0.35, 1768.0, 1245.0)}}
LIST_INSET_FILES = {"13": "13_inset_list.json"}
# Parts left out of an inset map only: Minamitorishima, ~1,200 km east of Chichijima, would
# make the Ogasawara frame as wide as the whole map.
INSET_DROP_EAST_OF = {"13421": 2500.0}
FRAME_PADDING = {"13": 2.0, "46": 6.0, "47": 6.0}

# Prefecture parts (spec 012 plan decisions 2-4): one region per prefecture, dissolved from
# the simplified municipalities, with each distant island group as its own part
# "<code>:<group>", so the groups move exactly as their municipalities do. The loader joins
# the parts; their IDs never reach the user.
PREFECTURE_FILES = {
    "in_place": "prefectures.json",  # all 47 and every group part, in place
    "inset": "prefectures_inset.json",  # group parts moved as in <PP>_inset.json
    "inset_list": "prefectures_inset_list.json",  # Tokyo's parts moved as in a list
}
PREFECTURE_METADATA = {
    **METADATA,
    "id_scheme": "都道府県コード JIS X 0401 (2 digits); island groups as <code>:<group>",
    # group -> its municipality codes, as municipalities() gives it, so a list of
    # prefectures needs no municipality file
    "island_groups": {g: codes for groups in ISLAND_GROUPS.values() for g, codes in groups.items()},
}

Box = tuple[float, float, float, float]
_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def _fmt(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _rings(d: str) -> list[list[tuple[float, float]]]:
    if set(re.sub(r"[-\d.\s]", "", d)) - {"M", "Z"}:
        raise ValueError("expected only absolute M/Z commands from mapshaper")
    rings = []
    for part in re.findall(r"M[^M]*", d):
        nums = [float(n) for n in _NUM.findall(part)]
        rings.append(list(zip(nums[0::2], nums[1::2], strict=True)))
    return rings


def _ring_box(ring: list[tuple[float, float]]) -> Box:
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return (min(xs), min(ys), max(xs), max(ys))


def _union(boxes: list[Box]) -> Box:
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def _box(outline: Outline, region_id: str) -> Box:
    return _union([e.bounds() for e in outline.regions[region_id] if not isinstance(e, str)])


def _intersects(a: Box, b: Box) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _contains(outer: Box, inner: Box) -> bool:
    return (
        outer[0] <= inner[0]
        and outer[1] <= inner[1]
        and inner[2] <= outer[2]
        and inner[3] <= outer[3]
    )


def _with_viewbox(regions: dict, metadata: dict) -> Outline:
    """Outline whose viewBox is computed from its own coordinates (2% padding)."""
    md = {k: v for k, v in metadata.items() if k != "viewBox"}
    vx, vy, vw, vh = Outline(regions=Regions(regions), metadata=md).viewbox()
    md["viewBox"] = f"{_fmt(vx)} {_fmt(vy)} {_fmt(vw)} {_fmt(vh)}"
    return Outline(regions=Regions(regions), metadata=md)


def _move(
    elem: SvgPath,
    rid: str,
    origin: tuple[float, float],
    scale: float,
    to: tuple[float, float],
) -> SvgPath:
    out = []
    for ring in _rings(str(elem.d)):
        if ring[0][0] > INSET_DROP_EAST_OF.get(rid, float("inf")):
            continue
        pts = [(to[0] + (x - origin[0]) * scale, to[1] + (y - origin[1]) * scale) for x, y in ring]
        out.append("M " + " ".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts) + " Z")
    return dataclasses.replace(elem, d=" ".join(out))


def part_id(pref: str, group: str) -> str:
    return f"{pref}:{group}"


def groups_by_code() -> dict[str, str]:
    """Municipality code -> its island group's part ID, for build.sh's prefecture dissolve."""
    return {
        code: part_id(pref, group)
        for pref, groups in ISLAND_GROUPS.items()
        for group, codes in groups.items()
        for code in codes
    }


def _group_box(outline: Outline, codes: list[str]) -> Box:
    boxes = []
    for rid in codes:
        for e in outline.regions[rid]:
            for ring in _rings(str(e.d)):  # type: ignore[union-attr]
                if ring[0][0] <= INSET_DROP_EAST_OF.get(rid, float("inf")):
                    boxes.append(_ring_box(ring))
    return _union(boxes)


def _frame_boxes(outline: Outline) -> list[Box]:
    nums = [float(n) for n in _NUM.findall(str(outline.regions[FRAMES][0].d))]  # type: ignore[union-attr]
    return [(nums[i], nums[i + 1], nums[i + 4], nums[i + 5]) for i in range(0, len(nums), 8)]


def _check_frames(pref: str, outline: Outline) -> None:
    """Frame i holds island group i; it must not touch the box of a region outside the group."""
    groups = list(ISLAND_GROUPS[pref].values())
    frames = _frame_boxes(outline)
    if len(frames) != len(groups):
        raise ValueError(f"{pref}: expected {len(groups)} frames, got {len(frames)}")
    for codes, frame in zip(groups, frames, strict=True):
        for rid in codes:
            if not _contains(frame, _box(outline, rid)):
                raise ValueError(f"{pref}: inset frame {frame} does not contain {rid}")
        for rid in outline.main_regions():
            if rid not in codes and _intersects(frame, _box(outline, rid)):
                raise ValueError(f"{pref}: inset frame {frame} overlaps the box of {rid}")


def check_list_frames(maps: dict[str, Outline]) -> None:
    """In the maps a list joins, no frame may touch another frame or a region outside its group."""
    boxes = {rid: _box(o, rid) for o in maps.values() for rid in o.main_regions()}
    frames = []
    for outline in maps.values():
        if FRAMES in outline.regions:
            groups = outline.metadata["island_groups"].values()
            frames += zip(groups, _frame_boxes(outline), strict=True)
    for i, (codes, frame) in enumerate(frames):
        for _, other in frames[i + 1 :]:
            if _intersects(frame, other):
                raise ValueError(f"inset frame {frame} overlaps the frame {other}")
        for rid, box in boxes.items():
            if rid not in codes and _intersects(frame, box):
                raise ValueError(f"inset frame {frame} overlaps the box of {rid}")


def inset(pref: str, outline: Outline, placement: dict[str, tuple[float, float, float]]) -> Outline:
    regions = dict(outline.regions)
    parts = []
    p = FRAME_PADDING[pref]
    for group, codes in ISLAND_GROUPS[pref].items():
        scale, tx, ty = placement[group]
        gx0, gy0, gx1, gy1 = _group_box(outline, codes)
        for rid in codes:
            regions[rid] = [_move(e, rid, (gx0, gy0), scale, (tx, ty)) for e in regions[rid]]  # type: ignore[arg-type]
        x0, y0 = tx - p, ty - p
        x1, y1 = tx + (gx1 - gx0) * scale + p, ty + (gy1 - gy0) * scale + p
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        parts.append("M " + " ".join(f"{_fmt(x)} {_fmt(y)}" for x, y in corners) + " Z")
    regions[FRAMES] = [SvgPath(d=" ".join(parts))]
    framed = _with_viewbox(regions, dict(outline.metadata))
    framed = framed.set_overlays([FRAMES]).path_as_line(FRAMES)
    _check_frames(pref, framed)
    return framed


def move_parts(
    pref: str,
    parts: Outline,
    municipalities: Outline,
    placement: dict[str, tuple[float, float, float]],
) -> dict:
    """``pref``'s group parts moved as ``inset`` moves the group's municipalities (same origin)."""
    moved = {}
    for group, codes in ISLAND_GROUPS[pref].items():
        scale, tx, ty = placement[group]
        gx0, gy0, _, _ = _group_box(municipalities, codes)
        drop = next((c for c in codes if c in INSET_DROP_EAST_OF), "")
        pid = part_id(pref, group)
        moved[pid] = [_move(e, drop, (gx0, gy0), scale, (tx, ty)) for e in parts.regions[pid]]  # type: ignore[arg-type]
    return moved


def _parts_of(kind: str) -> list[str]:
    groups = [(p, g) for p, gs in ISLAND_GROUPS.items() for g in gs]
    if kind == "in_place":
        return [f"{i:02d}" for i in range(1, 48)] + [part_id(p, g) for p, g in groups]
    if kind == "inset":
        return [part_id(p, g) for p, g in groups]
    return [part_id(p, g) for p in INSETS_IN_A_LIST for g in ISLAND_GROUPS[p]]


def validate_prefectures(
    kind: str, outline: Outline, index: dict[str, list[tuple[str, str]]]
) -> None:
    """Fail loudly if a prefecture parts file lacks a part, has an extra one or wrong metadata."""
    md = outline.metadata
    for key, value in PREFECTURE_METADATA.items():
        if md.get(key) != value:
            raise ValueError(f"{kind}: metadata[{key!r}] is {md.get(key)!r}")
    if sorted(outline.main_regions()) != sorted(_parts_of(kind)) or outline.overlay_ids():
        raise ValueError(f"{kind}: parts differ from the prefectures and island groups")
    names = md.get("names", {})
    if sorted(names.get("ja", {})) != sorted(index) or sorted(names.get("en", {})) != sorted(index):
        raise ValueError(f"{kind}: names must cover the 47 prefectures in ja and en")


def _vertex_set(outline: Outline, ids: list[str]) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for rid in ids:
        for e in outline.regions[rid]:
            nums = _NUM.findall(str(e.d))  # type: ignore[union-attr]
            out.update(zip(nums[0::2], nums[1::2], strict=True))
    return out


def check_parts_on_lines(
    parts: Outline, ids: list[str], municipalities: Outline, codes: list[str]
) -> None:
    """Every vertex of the parts ``ids`` is a vertex of the municipalities ``codes``."""
    extra = _vertex_set(parts, ids) - _vertex_set(municipalities, codes)
    if extra:
        raise ValueError(f"{ids}: {len(extra)} vertices not on the municipalities' lines")


def read_index(path: Path) -> dict[str, list[tuple[str, str]]]:
    """Prefecture code -> [(municipality code, name)], from index.csv."""
    out: dict[str, list[tuple[str, str]]] = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            out.setdefault(row["pref"], []).append((row["code"], row["name"]))
    return out


def read_wards(path: Path) -> dict[str, dict[str, list[str]]]:
    """Prefecture code -> {whole's code: [ward codes]}, from index.csv's parent column."""
    out: dict[str, dict[str, list[str]]] = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["parent"]:
                out.setdefault(row["pref"], {}).setdefault(row["parent"], []).append(row["code"])
    return out


def validate_wholes(
    pref: str, wholes: Outline, outline: Outline, wards: dict[str, dict[str, list[str]]]
) -> None:
    """``wholes`` has one region per whole of ``pref``, each covering exactly its wards' box."""
    md = wholes.metadata
    for key, value in METADATA.items():
        if md.get(key) != value:
            raise ValueError(f"{pref} wholes: metadata[{key!r}] is {md.get(key)!r}")
    names = {code: name for name, code in PARENTS.items() if code in wards[pref]}
    if sorted(wholes.main_regions()) != sorted(wards[pref]) or md.get("names") != {"ja": names}:
        raise ValueError(f"{pref} wholes: regions or names differ from the wards in index.csv")
    for code, members in wards[pref].items():
        got = _box(wholes, code)
        want = _union([_box(outline, w) for w in members])
        if max(abs(a - b) for a, b in zip(got, want, strict=True)) > 0.01:
            raise ValueError(f"{pref} wholes: {code} box {got} is not its wards' box {want}")


def validate(
    pref: str,
    outline: Outline,
    index: dict[str, list[tuple[str, str]]],
    wards: dict[str, dict[str, list[str]]],
    *,
    inset_map: bool,
) -> None:
    """Fail loudly if ``outline`` does not match the contract for prefecture ``pref``."""
    md = outline.metadata
    for key, value in METADATA.items():
        if md.get(key) != value:
            raise ValueError(f"{pref}: metadata[{key!r}] is {md.get(key)!r}")
    if "R 7JHf 351" not in md["credit"] or "2026年1月1日時点" not in md["credit"]:
        raise ValueError(f"{pref}: credit lacks the approval number or the date")
    expected = dict(index[pref])
    ids = list(outline.main_regions())
    if sorted(ids) != sorted(expected):
        raise ValueError(f"{pref}: region ids differ from index.csv")
    if md.get("names") != {"ja": expected}:
        raise ValueError(f"{pref}: names differ from index.csv")
    if (pref in ISLAND_GROUPS) != ("island_groups" in md):
        raise ValueError(f"{pref}: island_groups metadata wrong")
    if md.get("wards") != wards.get(pref):
        raise ValueError(f"{pref}: wards metadata differs from index.csv")
    if inset_map:
        if outline.overlay_ids() != [FRAMES] or FRAMES not in md.get("lines_as_path", []):
            raise ValueError(f"{pref}: {FRAMES} must be an overlay marked with path_as_line")
        _check_frames(pref, outline)
    elif outline.overlay_ids():
        raise ValueError(f"{pref}: unexpected overlay {outline.overlay_ids()}")


def main(work: Path) -> None:
    japan = Outline.from_svg(work / "japan.svg")
    rows = []
    pref_names: dict[str, str] = {}
    with open(work / "japan_names.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["PARENT"] and r["PARENT"] not in PARENTS:
                raise ValueError(f"{r['N03_007']}: whole {r['PARENT']!r} is not in PARENTS")
            rows.append(
                {
                    "code": r["N03_007"],
                    "pref": r["N03_007"][:2],
                    "name": r["N03_004"] + r["N03_005"],
                    "parent": PARENTS.get(r["PARENT"], ""),
                }
            )
            pref_names[r["N03_007"][:2]] = r["N03_001"]
    unused = set(PARENTS.values()) - {r["parent"] for r in rows}
    if unused:
        raise ValueError(f"PARENTS rows with no wards: {sorted(unused)}")
    rows.sort(key=lambda r: r["code"])
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_DIR / "index.csv", "w", encoding="utf-8", newline="") as f:
        fields = ["code", "pref", "name", "parent"]
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    index = read_index(DATA_DIR / "index.csv")
    wards = read_wards(DATA_DIR / "index.csv")

    for pref in (f"{i:02d}" for i in range(1, 48)):
        codes = [c for c, _ in index[pref]]
        md = {**METADATA, "names": {"ja": dict(index[pref])}}
        if pref in ISLAND_GROUPS:
            md["island_groups"] = ISLAND_GROUPS[pref]
        if pref in wards:
            md["wards"] = wards[pref]
        outline = _with_viewbox({c: japan.regions[c] for c in codes}, md)
        maps = [(f"{pref}.json", lambda o=outline: o, False)]
        if pref in ISLAND_GROUPS:
            maps.append(
                (f"{pref}_inset.json", lambda o=outline, p=pref: inset(p, o, INSETS[p]), True)
            )
        if pref in INSETS_IN_A_LIST:
            maps.append(
                (
                    LIST_INSET_FILES[pref],
                    lambda o=outline, p=pref: inset(p, o, INSETS_IN_A_LIST[p]),
                    True,
                )
            )
        for filename, make, is_inset in maps:
            o = make()
            out = DATA_DIR / filename
            o.to_json(out)
            validate(pref, Outline.from_json(out), index, wards, inset_map=is_inset)  # on disk
            print(f"{filename}: {len(o.main_regions())} regions, {out.stat().st_size} bytes")
        if pref in wards:
            names = {code: name for name, code in PARENTS.items() if code in wards[pref]}
            md = {**METADATA, "names": {"ja": names}}
            regions = {code: japan.regions[name] for code, name in names.items()}
            out = DATA_DIR / f"{pref}_wholes.json"
            _with_viewbox(regions, md).to_json(out)
            validate_wholes(pref, Outline.from_json(out), outline, wards)
            print(f"{out.name}: {len(names)} wholes, {out.stat().st_size} bytes")
    files = {p: f"{p}.json" for p in index} | LIST_INSET_FILES
    check_list_frames({p: Outline.from_json(DATA_DIR / f) for p, f in files.items()})
    write_prefectures(japan, index, dict(sorted(pref_names.items())))


def write_prefectures(
    japan: Outline, index: dict[str, list[tuple[str, str]]], pref_names: dict[str, str]
) -> None:
    """The three prefecture parts files, each checked against the municipality files."""
    en = load_sample("japan").metadata["names"]["en"]
    md = {**PREFECTURE_METADATA, "names": {"ja": pref_names, "en": {c: en[c] for c in pref_names}}}
    in_place = Outline(regions=Regions({p: japan.regions[p] for p in _parts_of("in_place")}))
    muni = {p: Outline.from_json(DATA_DIR / f"{p}.json") for p in index}
    for pref, munis in muni.items():
        ids = [p for p in _parts_of("in_place") if p.split(":")[0] == pref]
        check_parts_on_lines(in_place, ids, munis, list(munis.main_regions()))
    moved = {
        "in_place": dict(in_place.regions),
        "inset": {
            k: v
            for p in ISLAND_GROUPS
            for k, v in move_parts(p, in_place, muni[p], INSETS[p]).items()
        },
        "inset_list": {
            k: v
            for p in INSETS_IN_A_LIST
            for k, v in move_parts(p, in_place, muni[p], INSETS_IN_A_LIST[p]).items()
        },
    }
    for kind, regions in moved.items():
        out = DATA_DIR / PREFECTURE_FILES[kind]
        _with_viewbox(regions, md).to_json(out)
        written = Outline.from_json(out)
        validate_prefectures(kind, written, index)
        if kind != "in_place":
            for pid in written.main_regions():
                pref, group = pid.split(":")
                file = f"{pref}_inset.json" if kind == "inset" else LIST_INSET_FILES[pref]
                codes = ISLAND_GROUPS[pref][group]
                check_parts_on_lines(written, [pid], Outline.from_json(DATA_DIR / file), codes)
        print(f"{out.name}: {len(written.main_regions())} parts, {out.stat().st_size} bytes")


if __name__ == "__main__":
    if sys.argv[1] == "--groups-json":
        print(json.dumps(groups_by_code(), ensure_ascii=False))
    else:
        main(Path(sys.argv[1]))
