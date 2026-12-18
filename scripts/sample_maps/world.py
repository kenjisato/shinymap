"""The ``world`` sample map: no inset frames; four ids renamed to their newer codes."""

from __future__ import annotations

from pathlib import Path

import common

from shinymap.outline import Outline

RENAMES = {"ESH": "SAH", "PSE": "PSX", "SSD": "SDS", "XKX": "KOS"}  # new -> Natural Earth
SPEC = {
    "name": "world",
    "source": "Natural Earth 1:110m Admin 0 – Countries, v5.1.1",
    "source_url": f"{common.NE}/110m/cultural/ne_110m_admin_0_countries.zip",
    "id_scheme": "ISO 3166-1 alpha-3 (see NOTICE for exceptions)",
    "id_pattern": r"[A-Z]{3}",
    "count": 176,
    "names": {"en": "NAME"},
    "id_column": "ADM0_A3",
}


def build(work: Path) -> Outline:
    outline, names = common.read(SPEC, work, ids={old: new for new, old in RENAMES.items()})
    outline = common.with_metadata(SPEC, outline.relabel(RENAMES), names)
    validate(outline)
    return outline


def validate(outline: Outline) -> None:
    common.validate(SPEC, outline, frames=0)
    ids = outline.main_regions()
    for new in RENAMES:
        if new not in ids:
            raise ValueError(f"world: renamed id {new!r} missing")
    for old in RENAMES.values():
        if old in ids:
            raise ValueError(f"world: id {old!r} should have been renamed")
