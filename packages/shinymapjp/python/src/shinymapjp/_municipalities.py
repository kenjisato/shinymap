"""Japan's municipalities from 国土数値情報（行政区域データ）N03, 2026 edition (spec 010)."""

from __future__ import annotations

import json
from collections.abc import Sequence
from importlib import resources
from typing import Any, Literal, get_args

from shinymap.outline import Outline
from shinymap.outline._regions import Regions

Islands = Literal["inset", "in_place", "omit"]

PREF_CODES = [f"{i:02d}" for i in range(1, 48)]
_INSET_PREFS = ("13", "46", "47")  # the prefectures with distant island groups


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


def municipalities(pref: str | Sequence[str], *, islands: Islands = "inset") -> Outline:
    """The municipalities (市区町村) of one prefecture, or of several, as one map.

    Each region is a municipality, keyed by its 5-digit 地方公共団体コード (`"27128"`
    for 大阪市中央区); a designated city's wards are separate regions and the city
    itself is not. `outline.metadata["names"]["ja"]` maps each code to its name.
    Boundaries are as of 2026-01-01.

    All maps share one coordinate system, so a list of neighboring prefectures joins
    along their borders, and `municipalities("27").viewbox()` is the `view_box` that
    zooms a larger map containing Osaka to Osaka.

    Tokyo, Kagoshima and Okinawa have distant island groups (listed in
    `outline.metadata["island_groups"]`), placed by `islands`:

    - `"inset"`: each group moved near the mainland inside a frame. Tokyo's groups
      are drawn smaller, and its inset map leaves out Minamitorishima. For a single
      prefecture only: with a list that includes `"13"`, `"46"` or `"47"` it is an
      error.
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

    Returns:
        A new Outline on each call.

    Raises:
        ValueError: For an unknown code, an empty list, a repeated code, an unknown
            `islands`, or `islands="inset"` with a list that includes a prefecture
            with island groups.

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

        ```
    """
    codes = _codes(pref)
    if islands not in get_args(Islands):
        raise ValueError(f"islands must be one of {get_args(Islands)}, got {islands!r}")
    if len(codes) > 1 and islands == "inset" and set(codes) & set(_INSET_PREFS):
        raise ValueError(
            'islands="inset" is for a single prefecture; for a list that includes '
            f"{sorted(set(codes) & set(_INSET_PREFS))}, use islands='in_place' or 'omit'"
        )

    if len(codes) == 1 and islands != "omit":
        name = f"{codes[0]}_inset.json" if islands == "inset" and codes[0] in _INSET_PREFS else ""
        return Outline.from_dict(_load(name or f"{codes[0]}.json"))

    regions: dict[str, Any] = {}
    names: dict[str, str] = {}
    groups: dict[str, list[str]] = {}
    metadata: dict[str, Any] = {}
    for code in codes:
        part = Outline.from_dict(_load(f"{code}.json"))
        regions.update(part.regions)
        names.update(part.metadata["names"]["ja"])
        groups.update(part.metadata.get("island_groups", {}))
        metadata = {k: v for k, v in part.metadata.items() if k != "viewBox"}
    if islands == "omit":
        dropped = {c for group in groups.values() for c in group}
        regions = {k: v for k, v in regions.items() if k not in dropped}
        names = {k: v for k, v in names.items() if k not in dropped}
    metadata["names"] = {"ja": names}
    if groups:
        metadata["island_groups"] = groups
    else:
        metadata.pop("island_groups", None)
    outline = Outline(regions=Regions(regions), metadata=metadata)
    x, y, w, h = outline.viewbox()
    return outline.update_metadata({"viewBox": f"{x:g} {y:g} {w:g} {h:g}"})
