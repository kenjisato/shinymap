"""Japan's municipalities from 国土数値情報（行政区域データ）N03, 2026 edition (spec 010)."""

from __future__ import annotations

import json
from collections.abc import Sequence
from importlib import resources
from typing import Any, Literal, get_args

from shinymap.outline import Outline
from shinymap.outline._regions import Regions
from shinymap.svg import Path as SvgPath

Islands = Literal["inset", "in_place", "omit"]
Wards = Literal["all", "special", "none"]

PREF_CODES = [f"{i:02d}" for i in range(1, 48)]
_INSET_PREFS = ("13", "46", "47")  # the prefectures with distant island groups
# Insets in a map of several prefectures: Tokyo's alone would lie over Chiba (plan decision 4).
_LIST_INSETS = {"13": "13_inset_list.json", "46": "46_inset.json", "47": "47_inset.json"}
_FRAMES = "_inset_frames"
_SPECIAL_WARDS = "13100"  # 特別区部, Tokyo's 23 special wards as one


def _load(filename: str) -> dict[str, Any]:
    data = resources.files("shinymapjp").joinpath("data", "municipalities", filename)
    result: dict[str, Any] = json.loads(data.read_text("utf-8"))
    return result


def _codes(pref: str | Sequence[str]) -> list[str]:
    prefs = [pref] if isinstance(pref, str) else pref
    valid = "a prefecture code '01' to '47', or a list of them"
    if not isinstance(prefs, Sequence) or not prefs:
        raise ValueError(f"pref must be {valid}, got {pref!r}")
    bad = [p for p in prefs if p not in PREF_CODES]
    if bad:
        raise ValueError(f"pref must be {valid}; not valid: {bad!r}")
    if len(set(prefs)) != len(prefs):
        raise ValueError(f"pref lists a prefecture more than once: {list(prefs)!r}")
    return sorted(prefs)


def _merge_wards(outline: Outline, wards: Wards) -> Outline:
    """Replace wards by their whole city (and, for "none", Tokyo's by 特別区部)."""
    merged = {
        parent: members
        for parent, members in outline.metadata.get("wards", {}).items()
        if wards == "none" or parent != _SPECIAL_WARDS
    }
    if not merged:
        return outline
    wholes: dict[str, Any] = {}
    names = dict(outline.metadata["names"]["ja"])
    for pref in sorted({parent[:2] for parent in merged}):
        part = Outline.from_dict(_load(f"{pref}_wholes.json"))
        wholes.update(part.regions)
        names.update(part.metadata["names"]["ja"])
    parent_of = {w: parent for parent, members in merged.items() for w in members}
    regions: dict[str, Any] = {}
    for rid, elems in outline.regions.items():
        parent = parent_of.get(rid)
        if parent is None:
            regions[rid] = elems
        elif parent not in regions:  # the whole takes its first ward's place
            regions[parent] = wholes[parent]
    metadata = {**outline.metadata, "names": {"ja": {r: names[r] for r in regions if r in names}}}
    return Outline(regions=Regions(regions), metadata=metadata)


def municipalities(
    pref: str | Sequence[str],
    *,
    islands: Islands = "inset",
    wards: Wards = "all",
) -> Outline:
    """The municipalities (市区町村) of one prefecture, or of several, as one map.

    Each region is a municipality, keyed by its 5-digit 地方公共団体コード (`"27128"`
    for 大阪市中央区). `outline.metadata["names"]["ja"]` maps each code to its name.
    Boundaries are as of 2026-01-01.

    `wards` says which wards are regions, matching e-Stat's municipal levels:

    - `"all"`: a designated city's wards (`"27128"`) and Tokyo's special wards
      (`"13101"`) are each a region; the designated city itself is not.
    - `"special"`: each designated city is one region (`"27100"` 大阪市); Tokyo's
      special wards stay separate, since each is a municipality.
    - `"none"`: designated cities whole, and Tokyo's 23 special wards one region,
      `"13100"` 特別区部.

    `outline.metadata["wards"]` lists each whole's ward codes (`{"27100": [...]}`),
    to sum ward-level data to the city.

    All maps share one coordinate system, so a list of neighboring prefectures joins
    along their borders, and `municipalities("27").viewbox()` is the `view_box` that
    zooms a larger map containing Osaka to Osaka.

    Tokyo, Kagoshima and Okinawa have distant island groups (listed in
    `outline.metadata["island_groups"]`), placed by `islands`:

    - `"inset"`: each group moved near the mainland inside a frame. Tokyo's groups
      are drawn smaller, and its inset map leaves out Minamitorishima. In a list,
      Tokyo's groups sit south of the Boso Peninsula instead, clear of Chiba; no
      frame overlaps another prefecture.
    - `"in_place"`: everything where it is.
    - `"omit"`: the municipalities of the island groups are not regions.

    For other prefectures all three give the same map.

    Source: 「国土数値情報（行政区域データ）」（国土交通省）をもとに shinymapjp 作成
    （2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）.
    The full credit line is `outline.metadata["credit"]`; show it when you publish a
    map. The data is CC BY 4.0. The maps are simplified illustrations, not for
    surveying or anything that needs positional accuracy.

    Args:
        pref: A JIS X 0401 prefecture code, `"01"` to `"47"`, or a list of them.
        islands: Placement of distant island groups.
        wards: Which wards are regions.

    Returns:
        A new Outline on each call.

    Raises:
        ValueError: For an unknown code, an empty list, a repeated code, an unknown
            `islands` or `wards`.

    Examples:
        ```pycon
        >>> from shinymapjp import municipalities
        >>> osaka = municipalities("27")
        >>> len(osaka.main_regions())
        72
        >>> osaka.metadata["names"]["ja"]["27128"]
        '大阪市中央区'
        >>> kinki = municipalities(["25", "26", "27", "28", "29", "30"])
        >>> len(kinki.main_regions())
        245
        >>> osaka_cities = municipalities("27", wards="special")
        >>> osaka_cities.metadata["names"]["ja"]["27100"], len(osaka_cities.main_regions())
        ('大阪市', 43)

        ```
    """
    codes = _codes(pref)
    if islands not in get_args(Islands):
        raise ValueError(f"islands must be one of {get_args(Islands)}, got {islands!r}")
    if wards not in get_args(Wards):
        raise ValueError(f"wards must be one of {get_args(Wards)}, got {wards!r}")
    if len(codes) == 1 and islands != "omit":
        name = f"{codes[0]}_inset.json" if islands == "inset" and codes[0] in _INSET_PREFS else ""
        single = Outline.from_dict(_load(name or f"{codes[0]}.json"))
        return single if wards == "all" else _merge_wards(single, wards)

    regions: dict[str, Any] = {}
    names: dict[str, str] = {}
    groups: dict[str, list[str]] = {}
    ward_lists: dict[str, list[str]] = {}
    frames: list[str] = []
    metadata: dict[str, Any] = {}
    for code in codes:
        listed = _LIST_INSETS.get(code) if islands == "inset" else None
        part = Outline.from_dict(_load(listed or f"{code}.json"))
        frames += [str(e.d) for e in part.regions.get(_FRAMES, [])]  # type: ignore[union-attr]
        regions.update({k: v for k, v in part.regions.items() if k != _FRAMES})
        names.update(part.metadata["names"]["ja"])
        groups.update(part.metadata.get("island_groups", {}))
        ward_lists.update(part.metadata.get("wards", {}))
        drop = {"viewBox", "overlay", "lines_as_path"}
        metadata = {k: v for k, v in part.metadata.items() if k not in drop}
    if islands == "omit":
        dropped = {c for group in groups.values() for c in group}
        regions = {k: v for k, v in regions.items() if k not in dropped}
        names = {k: v for k, v in names.items() if k not in dropped}
    metadata["names"] = {"ja": names}
    if groups:
        metadata["island_groups"] = groups
    else:
        metadata.pop("island_groups", None)
    if ward_lists:
        metadata["wards"] = ward_lists
    else:
        metadata.pop("wards", None)
    if frames:  # one overlay holding every prefecture's frames
        regions[_FRAMES] = [SvgPath(d=" ".join(frames))]  # type: ignore[arg-type]  # str is accepted
    outline = Outline(regions=Regions(regions), metadata=metadata)
    if frames:
        outline = outline.set_overlays([_FRAMES]).path_as_line(_FRAMES)
    if wards != "all":
        outline = _merge_wards(outline, wards)
    x, y, w, h = outline.viewbox()
    return outline.update_metadata({"viewBox": f"{x:g} {y:g} {w:g} {h:g}"})
