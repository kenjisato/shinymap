"""A more specific aes entry inherits the properties it does not set (#73).

For each region and state: region → group → type → __all (the user's entries),
then the wash. Before, every entry was resolved against the wash alone, so a
region entry dropped the user's group, type and __all looks.
"""

import pytest

from shinymap import Map, StillLife, Wash, aes, default_wash, output_map
from shinymap.outline import Outline

OUTLINE = Outline.from_dict(
    {
        "a": "M0 0 L10 0 L10 10 Z",
        "b": "M20 0 L30 0 L30 10 Z",
        "c": "M40 0 L50 0 L50 10 Z",
        "line": "M0 20 L50 20",
        "_metadata": {"groups": {"g": ["a", "b"]}},
    }
).path_as_line("line")


def look(aes_value, region, *, wash=default_wash, value=None, hovered=None):
    pic = StillLife(wash.build(OUTLINE, aes=aes_value, value=value), hovered=hovered)
    return pic.aes(region, is_hovered=hovered == region) if hovered else pic.aes(region)


@pytest.mark.unit
def test_region_inherits_group():
    a = look(
        aes.ByGroup(
            g=aes.Shape(stroke_color="#ff0000", stroke_width=3),
            a=aes.Shape(fill_color="#00ff00"),
        ),
        "a",
    )
    assert a["fill_color"] == "#00ff00"
    assert a["stroke_color"] == "#ff0000"
    assert a["stroke_width"] == 3


@pytest.mark.unit
def test_region_inherits_all_and_type():
    a = look(
        aes.ByGroup(
            __all=aes.Shape(stroke_color="#ff0000"),
            __shape=aes.Shape(stroke_width=4),
            a=aes.Shape(fill_color="#00ff00"),
        ),
        "a",
    )
    assert (a["fill_color"], a["stroke_color"], a["stroke_width"]) == ("#00ff00", "#ff0000", 4)


@pytest.mark.unit
def test_more_specific_wins_per_property():
    a = look(
        aes.ByGroup(
            __all=aes.Shape(stroke_color="#000001", stroke_width=1, fill_color="#000001"),
            __shape=aes.Shape(stroke_color="#000002", stroke_width=2),
            g=aes.Shape(stroke_color="#000003"),
            a=aes.Shape(fill_color="#000004"),
        ),
        "a",
    )
    assert a["fill_color"] == "#000004"  # region
    assert a["stroke_color"] == "#000003"  # group
    assert a["stroke_width"] == 2  # type


@pytest.mark.unit
def test_group_inherits_all():
    b = look(
        aes.ByGroup(__all=aes.Shape(stroke_color="#ff0000"), g=aes.Shape(fill_color="#00ff00")), "b"
    )
    assert (b["fill_color"], b["stroke_color"]) == ("#00ff00", "#ff0000")


@pytest.mark.unit
def test_region_inherits_group_select():
    entries = aes.ByGroup(
        g=aes.ByState(select=aes.Shape(fill_color="#ff0000")),
        a=aes.Shape(stroke_width=5),
    )
    a = look(entries, "a", value={"a": 1})
    assert a["fill_color"] == "#ff0000"


@pytest.mark.unit
def test_line_all_does_not_reach_shapes():
    a = look(
        aes.ByGroup(__all=aes.Line(stroke_color="#ff0000"), a=aes.Shape(fill_color="#00ff00")), "a"
    )
    assert a["stroke_color"] != "#ff0000"


@pytest.mark.unit
def test_wash_still_fills_the_rest():
    wc = Wash(shape=aes.Shape(fill_color="#eeeeee", stroke_color="#111111", stroke_width=1))
    a = look(aes.ByGroup(a=aes.Shape(fill_color="#00ff00")), "a", wash=wc)
    assert (a["fill_color"], a["stroke_color"], a["stroke_width"]) == ("#00ff00", "#111111", 1)


@pytest.mark.unit
def test_no_user_entries_unchanged():
    wc = Wash(shape=aes.Shape(fill_color="#eeeeee", stroke_color="#111111"))
    assert look(None, "c", wash=wc)["fill_color"] == "#eeeeee"


@pytest.mark.unit
def test_fill_color_keeps_output_map_look():
    """The case from #73: Map(fill_color=) over output_map(aes=Shape(stroke...))."""
    output_map("_cascade_out", OUTLINE, aes=aes.Shape(stroke_color="#ff0000", stroke_width=3))
    try:
        pic = StillLife(Map(fill_color={"a": "#00ff00"}), map_id="_cascade_out")
        a = pic.aes("a")
        assert (a["fill_color"], a["stroke_color"], a["stroke_width"]) == ("#00ff00", "#ff0000", 3)
    finally:
        from shinymap.uicore._registry import _static_map_params

        _static_map_params.pop("_cascade_out", None)


@pytest.mark.unit
def test_fill_color_keeps_group_look():
    output_map("_cascade_grp", OUTLINE, aes=aes.ByGroup(g=aes.Shape(stroke_color="#ff0000")))
    try:
        pic = StillLife(Map(fill_color={"a": "#00ff00"}), map_id="_cascade_grp")
        assert pic.aes("a")["stroke_color"] == "#ff0000"
    finally:
        from shinymap.uicore._registry import _static_map_params

        _static_map_params.pop("_cascade_grp", None)


@pytest.mark.unit
def test_region_own_entry_applies_whatever_its_kind():
    """A region's own entry is used even if written for another element type (as before)."""
    line = look(aes.ByGroup(line=aes.Shape(stroke_color="#ff0000")), "line")
    assert line["stroke_color"] == "#ff0000"
