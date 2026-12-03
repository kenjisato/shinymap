"""Demo maps bundled with shinymap."""

from __future__ import annotations

import json
from importlib import resources
from typing import Literal, get_args

from ._outline import Outline

DemoName = Literal["world", "us_states", "japan"]


def load_demo(name: DemoName) -> Outline:
    """Load one of the demo maps bundled with shinymap.

    The maps are derived from Natural Earth (public domain) and work offline.
    Region IDs are ISO 3166-1 alpha-3 codes for `"world"` (except `CYN`, `SOL` and
    `XKX`, which have no ISO code; see `shinymap/outline/demo/NOTICE.md`), USPS
    codes for `"us_states"` and JIS X 0401 codes (`"01"` to `"47"`) for `"japan"`.
    `outline.metadata["names"]` maps each ID to its name, by language
    (`"en"`, and `"ja"` for `"japan"`). `"japan"` and `"us_states"` also have an
    `_inset_frames` overlay: the frames around Okinawa, Alaska and Hawaii.

    Args:
        name: `"world"`, `"us_states"` or `"japan"`

    Returns:
        A new Outline on each call, so it can be transformed freely

    Raises:
        ValueError: If `name` is not one of the demo maps

    Examples:
        ```pycon
        >>> from shinymap.outline import load_demo
        >>> outline = load_demo("japan")
        >>> len(outline.main_regions())
        47
        >>> outline.metadata["names"]["en"]["13"]
        'Tokyo'

        ```
    """
    valid = get_args(DemoName)
    if name not in valid:
        raise ValueError(f"Unknown demo map {name!r}. Valid names: {', '.join(valid)}")
    text = resources.files("shinymap.outline").joinpath("demo", f"{name}.json").read_text("utf-8")
    return Outline.from_dict(json.loads(text))
