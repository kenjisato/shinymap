"""Japan's 47 prefectures at their true shapes (spec 009)."""

from __future__ import annotations

from shinymap.outline import Outline, load_sample


def prefectures() -> Outline:
    """Japan's 47 prefectures at their true shapes.

    This is shinymap's `japan` sample map, offered here next to `tile_grid()` so that
    every Japan map is in shinymapjp: shapes from Natural Earth 1:10m (public domain),
    with Okinawa in an inset frame. Region IDs are JIS X 0401 codes (`"01"` to `"47"`)
    and `outline.metadata["names"]` maps each ID to its name in `"en"` and `"ja"`, as
    in `tile_grid()`, so data keyed by code works on both.

    The map has no labels: Tokyo or Kagawa are too small for text. Use `tile_grid()`
    for labels, or for equal areas.

    Returns:
        A new Outline on each call, the same as `load_sample("japan")`.

    Examples:
        ```pycon
        >>> from shinymapjp import prefectures
        >>> outline = prefectures()
        >>> len(outline.main_regions())
        47
        >>> outline.metadata["names"]["ja"]["13"]
        '東京都'

        ```
    """
    return load_sample("japan")
