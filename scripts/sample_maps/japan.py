"""The ``japan`` sample map: one frame around Okinawa and Kagoshima's Amami Islands (#251).

build.sh moves both by the same shift; the Amami Islands arrive as region ``"46:amami"``,
which is framed with Okinawa and then joined to ``"46"`` as its second element.
"""

from __future__ import annotations

from pathlib import Path

import common

from shinymap.outline import Outline
from shinymap.outline._regions import Regions

AMAMI = "46:amami"
SPEC = {
    "name": "japan",
    "source": "Natural Earth 1:10m Admin 1 – States, Provinces, v5.1.1",
    "source_url": f"{common.NE}/10m/cultural/ne_10m_admin_1_states_provinces.zip",
    "id_scheme": "JIS X 0401",
    "id_pattern": r"\d{2}",
    "count": 47,
    "names": {"en": "name", "ja": "name_ja"},
    "id_column": "code",
}


def build(work: Path) -> Outline:
    outline, names = common.read(SPEC, work)
    outline = common.with_metadata(SPEC, outline, names)
    frame = common.frame_around([common.box(outline, "47"), common.box(outline, AMAMI)])
    regions = {rid: list(els) for rid, els in outline.regions.items() if rid != AMAMI}
    regions["46"] += outline.regions[AMAMI]
    outline = Outline(regions=Regions(regions), metadata=dict(outline.metadata))
    outline = common.add_frames(outline, [frame])
    validate(outline)
    return outline


def validate(outline: Outline) -> None:
    common.validate(SPEC, outline, frames=1)
    if sorted(outline.main_regions()) != [f"{i:02d}" for i in range(1, 48)]:
        raise ValueError("japan: ids must be exactly '01'..'47'")
    (frame,) = common.frame_boxes(outline)
    held = {"47": [common.box(outline, "47")], AMAMI: common.element_boxes(outline, "46")}
    common.check_frame("japan", outline, frame, held)
