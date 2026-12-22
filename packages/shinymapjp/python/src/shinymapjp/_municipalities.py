"""Japan's municipalities from 国土数値情報（行政区域データ）N03, 2026 edition (spec 010)."""

from __future__ import annotations

import csv
import json
from collections.abc import Sequence
from importlib import resources
from typing import Any, Literal, get_args

from shinymap.outline import Outline
from shinymap.outline._regions import Regions

DistantIslands = Literal["inset", "in_place", "omit"]
Wards = Literal["all", "special", "none"]

PREF_CODES = [f"{i:02d}" for i in range(1, 48)]
_INSET_PREFS = ("13", "46", "47")  # the prefectures with distant island groups
# In a map of several prefectures only Tokyo's groups move; alone they would lie over Chiba.
_LIST_INSETS = {"13": "13_inset_list.json"}
_FRAMES = "_inset_frames"
_SPECIAL_WARDS = "13100"  # 特別区部, Tokyo's 23 special wards as one
BORDERS = "prefecture_borders"  # group of the prefecture_borders=True lines, "_pref_<code>"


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


def _check_distant_islands(distant_islands: str) -> None:
    if distant_islands not in get_args(DistantIslands):
        raise ValueError(
            f"distant_islands must be one of {get_args(DistantIslands)}, got {distant_islands!r}"
        )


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
    distant_islands: DistantIslands = "inset",
    wards: Wards = "all",
    prefecture_borders: bool = False,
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
    `outline.metadata["island_groups"]`), placed by `distant_islands`:

    - `"inset"`: each group moved near the mainland inside a frame. Tokyo's groups
      are drawn smaller, and its inset map leaves out Minamitorishima. In a list,
      only Tokyo's groups move, south of the Boso Peninsula and clear of Chiba;
      Kagoshima's and Okinawa's stay where they are.
    - `"in_place"`: everything where it is.
    - `"omit"`: the municipalities of the island groups are not regions.

    For other prefectures all three give the same map.

    `prefecture_borders=True` draws each prefecture's outline over the map as a line,
    from `prefectures(pref)` (same data, same coordinates). The lines are not
    clickable and not in `main_regions()`. Their IDs are `"_pref_<code>"`, in the
    group `"prefecture_borders"`, so one entry styles them all:
    `aes.ByGroup(prefecture_borders=aes.Line(stroke_color="black", stroke_width=1.5))`.

    Source: 「国土数値情報（行政区域データ）」（国土交通省）をもとに shinymapjp 作成
    （2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）.
    The full credit line is `outline.metadata["credit"]`; show it when you publish a
    map. The data is CC BY 4.0. The maps are simplified illustrations, not for
    surveying or anything that needs positional accuracy.

    Args:
        pref: A JIS X 0401 prefecture code, `"01"` to `"47"`, or a list of them.
        distant_islands: Placement of distant island groups.
        wards: Which wards are regions.
        prefecture_borders: Draw the prefecture outlines over the map.

    Returns:
        A new Outline on each call.

    Raises:
        ValueError: For an unknown code, an empty list, a repeated code, an unknown
            `distant_islands` or `wards`.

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
    _check_distant_islands(distant_islands)
    if prefecture_borders:
        outline = municipalities(codes, distant_islands=distant_islands, wards=wards)
        return _with_borders(outline, codes, distant_islands)
    if wards not in get_args(Wards):
        raise ValueError(f"wards must be one of {get_args(Wards)}, got {wards!r}")
    if len(codes) == 1 and (distant_islands != "omit" or codes[0] not in _INSET_PREFS):
        inset = distant_islands == "inset" and codes[0] in _INSET_PREFS
        single = Outline.from_dict(_load(f"{codes[0]}_inset.json" if inset else f"{codes[0]}.json"))
        return single if wards == "all" else _merge_wards(single, wards)

    regions: dict[str, Any] = {}
    names: dict[str, str] = {}
    groups: dict[str, list[str]] = {}
    ward_lists: dict[str, list[str]] = {}
    metadata: dict[str, Any] = {}
    for code in codes:
        listed = _LIST_INSETS.get(code) if distant_islands == "inset" else None
        part = Outline.from_dict(_load(listed or f"{code}.json"))
        regions.update(part.regions)
        names.update(part.metadata["names"]["ja"])
        groups.update(part.metadata.get("island_groups", {}))
        ward_lists.update(part.metadata.get("wards", {}))
        drop = {"viewBox", "overlay", "lines_as_path"}
        metadata = {k: v for k, v in part.metadata.items() if k not in drop}
    if distant_islands == "omit":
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
    outline = Outline(regions=Regions(regions), metadata=metadata)
    if _FRAMES in regions:  # only Tokyo's groups move in a list
        outline = outline.set_overlays([_FRAMES]).path_as_line(_FRAMES)
    if wards != "all":
        outline = _merge_wards(outline, wards)
    x, y, w, h = outline.viewbox()
    return outline.update_metadata({"viewBox": f"{x:g} {y:g} {w:g} {h:g}"})


def _with_borders(outline: Outline, codes: list[str], distant_islands: DistantIslands) -> Outline:
    """Add each prefecture's outline as a line in the overlay, grouped as BORDERS."""
    from ._prefectures import prefectures  # _prefectures imports this module

    borders = prefectures(codes, source="n03", distant_islands=distant_islands)
    lines = {f"_pref_{code}": borders.regions[code] for code in codes}
    groups = {**outline.metadata.get("groups", {}), BORDERS: list(lines)}
    return (
        Outline(
            regions=Regions({**outline.regions, **lines}),
            metadata={**outline.metadata, "groups": groups},
        )
        .move_layer("overlay", list(lines))
        .path_as_line(*lines)
    )


def municipality_codes(pref: str | Sequence[str] | None = None) -> list[dict[str, str]]:
    """Every code `municipalities()` can give a region, as rows for a table.

    One row per municipality, ward and whole city, with the keys `"code"` (5-digit
    地方公共団体コード), `"pref"` (JIS X 0401 prefecture code), `"name"` (Japanese)
    and `"parent"`: for a designated city's ward or a Tokyo special ward, the code of
    its city (`"27100"` 大阪市, `"13100"` 特別区部); `""` otherwise. A whole city has
    its own row, so data at any of e-Stat's municipal levels (`wards=` in
    `municipalities()`) finds its codes. Rows are sorted by code.

    `pandas.DataFrame(municipality_codes())` makes it a table to join with, for
    example, an e-Stat download on the code column (read that column as text, so
    leading zeros stay).

    Args:
        pref: A prefecture code, or a list of codes; `None` (the default) means all 47.

    Returns:
        A new list of rows on each call.

    Raises:
        ValueError: For an unknown code, an empty list or a repeated code.

    Examples:
        ```pycon
        >>> from shinymapjp import municipality_codes
        >>> rows = municipality_codes("27")
        >>> [r for r in rows if r["code"] in ("27100", "27128")]
        [{'code': '27100', 'pref': '27', 'name': '大阪市', 'parent': ''}, \
{'code': '27128', 'pref': '27', 'name': '大阪市中央区', 'parent': '27100'}]

        ```
    """
    codes = set(PREF_CODES if pref is None else _codes(pref))
    data = resources.files("shinymapjp").joinpath("data", "municipalities", "index.csv")
    rows = [
        row for row in csv.DictReader(data.read_text("utf-8").splitlines()) if row["pref"] in codes
    ]
    for whole_pref in sorted({row["parent"][:2] for row in rows if row["parent"]}):
        names = _load(f"{whole_pref}_wholes.json")["_metadata"]["names"]["ja"]
        rows += [{"code": c, "pref": whole_pref, "name": n, "parent": ""} for c, n in names.items()]
    return sorted(rows, key=lambda row: row["code"])
