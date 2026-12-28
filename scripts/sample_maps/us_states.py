"""The ``us_states`` sample map: Alaska and Hawaii in a frame each."""

from __future__ import annotations

from pathlib import Path

import common

from shinymap.outline import Outline

INSETS = ["AK", "HI"]  # one frame each, in this order
SPEC = {
    "name": "us_states",
    "source": "Natural Earth 1:50m Admin 1 – States, Provinces (with lakes), v5.1.1",
    "source_url": f"{common.NE}/50m/cultural/ne_50m_admin_1_states_provinces_lakes.zip",
    "id_scheme": "USPS",
    "id_pattern": r"[A-Z]{2}",
    "count": 51,
    "names": {"en": "name"},
    "id_column": "postal",
}


def build(work: Path) -> Outline:
    outline, names = common.read(SPEC, work)
    outline = common.with_metadata(SPEC, outline, names)
    frames = [common.frame_around([common.box(outline, rid)]) for rid in INSETS]
    outline = common.add_frames(outline, frames)
    validate(outline)
    return outline


def validate(outline: Outline) -> None:
    common.validate(SPEC, outline, frames=len(INSETS))
    for rid, frame in zip(INSETS, common.frame_boxes(outline), strict=True):
        common.check_frame("us_states", outline, frame, {rid: [common.box(outline, rid)]})
