"""Japan's 47 prefectures at their true shapes (spec 009; ``source="n03"``: spec 012)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Literal, get_args

from shinymap.outline import Outline, load_sample
from shinymap.outline._regions import Regions

from ._municipalities import (
    _FRAMES,
    _INSET_PREFS,
    _LIST_INSETS,
    PREF_CODES,
    DistantIslands,
    _codes,
    _load,
    municipalities,
)

Source = Literal["natural_earth", "n03"]
# Prefecture parts (spec 012 plan decision 4): "<code>" and "<code>:<island group>"
_PARTS = {
    "in_place": "prefectures.json",
    "inset": "prefectures_inset.json",
    "inset_list": "prefectures_inset_list.json",
}
_ID_SCHEME = "都道府県コード JIS X 0401 (2 digits)"


def prefectures(
    pref: str | Sequence[str] | None = None,
    *,
    source: Source = "natural_earth",
    distant_islands: DistantIslands | None = None,
) -> Outline:
    """Japan's prefectures at their true shapes.

    Region IDs are JIS X 0401 codes (`"01"` to `"47"`), and `outline.metadata["names"]`
    maps each ID to its name in `"en"` and `"ja"`, as in `tile_grid()` and
    `municipalities()`, so data keyed by code works on all of them. The map has no
    labels: Tokyo or Kagawa are too small for text. Use `tile_grid()` for labels, or for
    equal areas.

    Two sources:

    - `"natural_earth"` (default): shinymap's `japan` sample map, Natural Earth 1:10m
      (public domain), all 47 prefectures with Okinawa in an inset frame. Light, and
      needs no credit. It takes no `pref` or `distant_islands`.
    - `"n03"`: the prefectures dissolved from the municipality maps (国土数値情報 N03,
      2026 edition, CC BY 4.0), in the same coordinates. Borders lie exactly on the
      municipalities' outer borders, and for the same `pref` and `distant_islands` the
      view box equals `municipalities()`'s, so one view fits both, and the prefecture
      lines can be drawn over a municipality map. Show the credit in
      `outline.metadata["credit"]` when you publish the map (see `municipalities()`).

    Args:
        pref: For `source="n03"`: a prefecture code, or a list of codes; `None` (the
            default) means all 47.
        source: `"natural_earth"` or `"n03"`, as above.
        distant_islands: For `source="n03"`: where Tokyo's, Kagoshima's and Okinawa's
            distant island groups go, as in `municipalities()`: `"inset"` (the default),
            `"in_place"` or `"omit"`. The groups stay part of their prefecture's region.

    Returns:
        A new Outline on each call.

    Raises:
        ValueError: An unknown source; `pref` or `distant_islands` with the Natural
            Earth source; or input `municipalities()` would refuse.

    Examples:
        ```pycon
        >>> from shinymapjp import municipalities, prefectures
        >>> outline = prefectures()
        >>> len(outline.main_regions()), outline.metadata["names"]["ja"]["13"]
        (47, '東京都')
        >>> kyushu = prefectures(["40", "41", "42", "43", "44", "45", "46"], source="n03")
        >>> kyushu.metadata["names"]["ja"]["40"], len(kyushu.main_regions())
        ('福岡県', 7)
        >>> kyushu.viewbox() == municipalities(["40", "41", "42", "43", "44", "45", "46"]).viewbox()
        True

        ```
    """
    if source not in get_args(Source):
        raise ValueError(f"source must be one of {get_args(Source)}, got {source!r}")
    if source == "natural_earth":
        if pref is not None or distant_islands is not None:
            raise ValueError(
                'pref and distant_islands need source="n03"; the Natural Earth map is all '
                "of Japan with Okinawa in an inset"
            )
        return load_sample("japan")
    codes = PREF_CODES if pref is None else _codes(pref)
    islands: DistantIslands = "inset" if distant_islands is None else distant_islands
    # Same arguments, same frames and view box: take them from the municipality map
    muni = municipalities(codes if len(codes) > 1 else codes[0], distant_islands=islands)
    in_place = Outline.from_dict(_load(_PARTS["in_place"]))
    moved: dict[str, Any] = {}
    if islands == "inset":
        if len(codes) == 1 and codes[0] in _INSET_PREFS:
            moved = dict(Outline.from_dict(_load(_PARTS["inset"])).regions)
        elif any(code in _LIST_INSETS for code in codes):
            moved = dict(Outline.from_dict(_load(_PARTS["inset_list"])).regions)
    regions: dict[str, Any] = {}
    for code in codes:
        elements = list(in_place.regions[code])
        if islands != "omit":
            for part in in_place.regions:
                if part.startswith(f"{code}:"):
                    elements += moved.get(part, in_place.regions[part])
        regions[code] = elements
    names = in_place.metadata["names"]
    metadata = {k: v for k, v in muni.metadata.items() if k not in {"names", "wards", "overlay"}}
    metadata["id_scheme"] = _ID_SCHEME
    metadata["names"] = {lang: {c: names[lang][c] for c in codes} for lang in ("ja", "en")}
    if _FRAMES in muni.regions:
        regions[_FRAMES] = list(muni.regions[_FRAMES])
        metadata.pop("lines_as_path", None)
        outline = Outline(regions=Regions(regions), metadata=metadata)
        return outline.set_overlays([_FRAMES]).path_as_line(_FRAMES)
    return Outline(regions=Regions(regions), metadata=metadata)
