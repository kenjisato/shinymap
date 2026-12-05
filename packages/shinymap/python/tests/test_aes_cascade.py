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


# --- A region in several groups ------------------------------------------------


def _two_groups(order):
    return Outline.from_dict(
        {
            "a": "M0 0 L10 0 L10 10 Z",
            "b": "M20 0 L30 0 L30 10 Z",
            "_metadata": {"groups": {name: ["a"] for name in order}},
        }
    )


def _look_on(outline, aes_value, region="a"):
    return StillLife(default_wash.build(outline, aes=aes_value)).aes(region)


@pytest.mark.unit
@pytest.mark.parametrize("order", [("g1", "g2"), ("g2", "g1")])
def test_groups_merge_and_later_written_wins(order):
    """Properties merge across groups; on conflict the group written later in ByGroup
    wins, whatever the order of _metadata.groups."""
    entries = aes.ByGroup(
        g2=aes.Shape(fill_color="#ff0000", stroke_width=2),
        g1=aes.Shape(fill_color="#0000ff", stroke_color="#00ff00"),
    )
    a = _look_on(_two_groups(order), entries)
    assert a["fill_color"] == "#0000ff"  # g1 written later
    assert a["stroke_color"] == "#00ff00"  # only g1 sets it
    assert a["stroke_width"] == 2  # only g2 sets it


@pytest.mark.unit
def test_group_without_entry_does_not_hide_another():
    """a is in g1 (no entry) and g2 (entry): g2 applies, as in the browser."""
    a = _look_on(_two_groups(("g1", "g2")), aes.ByGroup(g2=aes.Shape(fill_color="#ff0000")))
    assert a["fill_color"] == "#ff0000"


@pytest.mark.unit
def test_region_entry_over_merged_groups():
    entries = aes.ByGroup(
        g1=aes.Shape(fill_color="#0000ff", stroke_color="#00ff00"),
        g2=aes.Shape(stroke_width=2),
        a=aes.Shape(fill_color="#123456"),
    )
    a = _look_on(_two_groups(("g1", "g2")), entries)
    assert (a["fill_color"], a["stroke_color"], a["stroke_width"]) == ("#123456", "#00ff00", 2)


@pytest.mark.unit
def test_payload_has_merged_entry_for_multi_group_region():
    """JS picks one entry per region, so the merge must be in the payload."""
    from shinymap.payload import build_aes_payload

    outline = _two_groups(("g1", "g2"))
    entries = aes.ByGroup(g2=aes.Shape(stroke_width=2), g1=aes.Shape(fill_color="#0000ff"))
    payload = build_aes_payload(default_wash.config.apply(entries, outline), outline)
    assert payload["a"]["base"]["fill_color"] == "#0000ff"
    assert payload["a"]["base"]["stroke_width"] == 2
    assert "b" not in payload  # regions in at most one group keep using the group entry


# --- Review of #79 (Codex) ---------------------------------------------------------


@pytest.mark.unit
def test_line_region_in_one_group_inherits_line_type():
    outline = Outline.from_dict(
        {"l": "M0 0 L10 0", "_metadata": {"groups": {"g": ["l"]}}}
    ).path_as_line("l")
    entries = aes.ByGroup(__line=aes.Line(stroke_width=9), g=aes.Line(stroke_color="#ff0000"))
    line = StillLife(default_wash.build(outline, aes=entries)).aes("l")
    assert (line["stroke_color"], line["stroke_width"]) == ("#ff0000", 9)


@pytest.mark.unit
def test_map_aes_group_wins_over_output_map_group():
    """Map() is layered over output_map(): a group it sets wins, even one output_map
    wrote first among overlapping groups."""
    outline = _two_groups(("g1", "g2"))
    output_map(
        "_cascade_layer",
        outline,
        aes=aes.ByGroup(g1=aes.Shape(fill_color="#ff0000"), g2=aes.Shape(fill_color="#00ff00")),
    )
    try:
        pic = StillLife(
            Map(aes=aes.ByGroup(g1=aes.Shape(fill_color="#0000ff"))), map_id="_cascade_layer"
        )
        assert pic.aes("a")["fill_color"] == "#0000ff"
    finally:
        from shinymap.uicore._registry import _static_map_params

        _static_map_params.pop("_cascade_layer", None)


@pytest.mark.unit
def test_region_select_inherits_the_fields_it_does_not_set():
    """A region's select that sets only the stroke keeps __all's and the group's select."""
    entries = aes.ByGroup(
        __all=aes.ByState(select=aes.Shape(fill_color="#3b82f6", stroke_width=3)),
        g=aes.ByState(select=aes.Shape(fill_opacity=0.5)),
        a=aes.ByState(select=aes.Shape(stroke_color="#ff0000")),
    )
    a = look(entries, "a", value={"a": 1})
    assert (a["fill_color"], a["fill_opacity"], a["stroke_color"], a["stroke_width"]) == (
        "#3b82f6",
        0.5,
        "#ff0000",
        3,
    )


@pytest.mark.unit
def test_region_hover_inherits_the_fields_it_does_not_set():
    entries = aes.ByGroup(
        __all=aes.ByState(hover=aes.Shape(stroke_color="#0f172a", stroke_width=4)),
        a=aes.ByState(hover=aes.Shape(fill_color="#ff0000")),
    )
    a = look(entries, "a", hovered="a")
    assert (a["fill_color"], a["stroke_color"], a["stroke_width"]) == ("#ff0000", "#0f172a", 4)


@pytest.mark.unit
def test_region_select_none_still_turns_select_off():
    entries = aes.ByGroup(
        __all=aes.ByState(select=aes.Shape(fill_color="#3b82f6")),
        a=aes.ByState(select=None),
    )
    assert look(entries, "a", value={"a": 1})["fill_color"] == look(entries, "a")["fill_color"]


@pytest.mark.unit
@pytest.mark.parametrize("region", ["a", "line"])
def test_top_level_bystate_none_turns_state_off_for_every_kind(region):
    """aes=aes.ByState(select=None, hover=None) beats the wash's type looks (#149)."""
    off = aes.ByState(select=None, hover=None)
    base = look(off, region)
    assert look(off, region, value={region: 1}) == base
    assert look(off, region, hovered=region) == base


@pytest.mark.unit
def test_map_select_layers_over_output_map_select():
    """Map(aes=...) over output_map(aes=...): a select field it leaves out is kept."""
    output_map(
        "cascade_select",
        OUTLINE,
        aes=aes.ByState(select=aes.Shape(fill_color="#3b82f6", stroke_width=3)),
    )
    m = Map(value={"a": 1}, aes=aes.ByState(select=aes.Shape(stroke_color="#ff0000")))
    a = StillLife(m, map_id="cascade_select").aes("a")
    assert (a["fill_color"], a["stroke_color"], a["stroke_width"]) == ("#3b82f6", "#ff0000", 3)
