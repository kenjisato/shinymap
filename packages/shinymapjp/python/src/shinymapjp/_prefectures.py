"""Japan's 47 prefectures at their true shapes (spec 009; ``source="n03"``: spec 012)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Literal, get_args

from shinymap.outline import Outline, Regions, load_sample

from ._municipalities import (
    _FRAMES,
    _INSET_PREFS,
    _LIST_INSETS,
    PREF_CODES,
    DistantIslands,
    _check_distant_islands,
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
    source: Source | None = None,
    distant_islands: DistantIslands | None = None,
) -> Outline:
    """Japan's prefectures at their true shapes.

    Region IDs are JIS X 0401 codes (`"01"` to `"47"`), and `outline.metadata["names"]`
    maps each ID to its name in `"en"` and `"ja"`, as in `tile_grid()` and
    `municipalities()`, so data keyed by code works on all of them. The map has no
    labels: Tokyo or Kagawa are too small for text. Use `tile_grid()` for labels, or for
    equal areas.

    Two sources. Left out, `source` is `"n03"` when `pref` or `distant_islands` is
    given (they mean something only there), and `"natural_earth"` otherwise:

    - `"natural_earth"`: shinymap's `japan` sample map, Natural Earth 1:10m
      (public domain), all 47 prefectures with Okinawa and Kagoshima's Amami Islands
      in an inset frame. Light, and needs no credit. It takes no `pref` or `distant_islands`.
    - `"n03"`: the prefectures dissolved from the municipality maps (国土数値情報 N03,
      2026 edition, CC BY 4.0), in the same coordinates. Borders lie exactly on the
      municipalities' outer borders, and for the same `pref` and `distant_islands` the
      view box equals `municipalities()`'s, so one view fits both, and the prefecture
      lines can be drawn over a municipality map. Show the credit in
      `outline.metadata["credit"]` when you publish the map (see `municipalities()`).

    Args:
        pref: A prefecture code, or a list of codes, from the N03 source; `None` (the
            default) means all 47.
        source: `"natural_earth"` or `"n03"`, as above. Left out, it follows from
            `pref` and `distant_islands`.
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
        >>> kyushu = prefectures(["40", "41", "42", "43", "44", "45", "46"])  # N03
        >>> kyushu.metadata["names"]["ja"]["40"], len(kyushu.main_regions())
        ('福岡県', 7)
        >>> kyushu.viewbox() == municipalities(["40", "41", "42", "43", "44", "45", "46"]).viewbox()
        True

        ```
    """
    if source is None:
        source = "natural_earth" if pref is None and distant_islands is None else "n03"
    if source not in get_args(Source):
        raise ValueError(f"source must be one of {get_args(Source)}, got {source!r}")
    if source == "natural_earth":
        if pref is not None or distant_islands is not None:
            raise ValueError(
                'pref and distant_islands need source="n03"; the Natural Earth map is all '
                "of Japan with Okinawa and Kagoshima's Amami Islands in an inset"
            )
        return load_sample("japan")
    codes = PREF_CODES if pref is None else _codes(pref)
    if distant_islands is not None:
        _check_distant_islands(distant_islands)
    islands: DistantIslands = "inset" if distant_islands is None else distant_islands
    in_place = Outline.from_dict(_load(_PARTS["in_place"]))
    # Frames and view box as municipalities() gives them for the same arguments. One
    # prefecture: from its municipality file. A list: computed from the parts, whose box
    # is their municipalities' box (dissolved from the same lines), plus Tokyo's frames.
    frames: list[Any] | None = None
    view_box: str | None = None
    if len(codes) == 1:
        muni = municipalities(codes[0], distant_islands=islands)
        frames = muni.regions.get(_FRAMES)
        view_box = muni.metadata["viewBox"]
    elif islands == "inset":
        for code in codes:
            if code in _LIST_INSETS:
                frames = Outline.from_dict(_load(_LIST_INSETS[code])).regions[_FRAMES]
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
    source_md = in_place.metadata
    names = source_md["names"]
    metadata = {
        k: v for k, v in source_md.items() if k not in {"names", "viewBox", "island_groups"}
    }
    metadata["id_scheme"] = _ID_SCHEME
    metadata["names"] = {lang: {c: names[lang][c] for c in codes} for lang in ("ja", "en")}
    groups = {g: c for g, c in source_md["island_groups"].items() if c[0][:2] in codes}
    if groups:
        metadata["island_groups"] = groups
    if frames is not None:
        regions[_FRAMES] = list(frames)
    outline = Outline(regions=Regions(regions), metadata=metadata)
    if frames is not None:
        outline = outline.set_overlays([_FRAMES]).path_as_line(_FRAMES)
    if view_box is None:
        x, y, w, h = outline.viewbox()
        view_box = f"{x:g} {y:g} {w:g} {h:g}"
    return outline.update_metadata({"viewBox": view_box})
