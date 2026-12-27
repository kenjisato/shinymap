"""Legend: a key beside the map (#124, spec 011)."""

import warnings

import pytest
from shiny.pytest import create_app_fixture

from shinymap import Legend, Map, StillLife, Wash, aes, default_wash, input_map, output_map
from shinymap.aes.color import (
    SEQUENTIAL_BLUE,
    scale_continuous,
    scale_diverging,
    scale_qualitative,
    scale_sequential,
)
from shinymap.mode import Count, Cycle, Display, Multiple, Single
from shinymap.outline import Outline, load_sample
from shinymap.svg import Rect, Text
from shinymap.uicore._registry import _page, settings_for
from shinymap.uicore._render_map import _build_payload

OUTLINE = Outline.from_dict(
    {
        "a": "M 0 0 L 10 0 L 10 10 Z",
        "b": "M 0 0 L 0 10 L 10 10 Z",
        "c": "M 20 0 L 30 0 L 30 10 Z",
        "_metadata": {"viewBox": "0 0 30 10"},
    }
)
IDS = ["a", "b", "c"]
JAPAN = load_sample("japan")


@pytest.fixture(autouse=True)
def _clear_registry():
    yield
    for key in [k for k in _page if k.startswith("_leg_")]:
        del _page[key]


def legend_ids(pic, kind):
    return [r for r in pic._outline.regions if r.startswith(f"_legend_{kind}")]


def texts(pic):
    return [pic._outline.regions[r][0].text for r in legend_ids(pic, "label")]


def squares(pic):
    return [pic.aes(r)["fill_color"] for r in legend_ids(pic, "box")]


def bounds(elements):
    xs0, ys0, xs1, ys1 = zip(*(e.bounds() for e in elements), strict=True)
    return min(xs0), min(ys0), max(xs1), max(ys1)


# --- Squares look as the map draws that color (SC-002) -----------------------

SCALES = {
    "continuous": scale_continuous({"a": 1.0, "b": 4.0}, IDS),
    "sequential": scale_sequential({"a": 1, "b": 3}, IDS),
    "diverging": scale_diverging({"a": -2.0, "b": 3.0, "c": 0.5}, IDS),
    "qualitative": scale_qualitative({"a": "x", "b": "y"}, IDS),
}


@pytest.mark.unit
@pytest.mark.parametrize("kind", SCALES)
def test_square_looks_like_a_region_of_its_color(kind):
    colors = SCALES[kind]
    wash = Wash(shape=aes.Shape(fill_color="white", stroke_color="dimgray", stroke_width=0.7))
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()), wash=wash)
    by_color = {pic.aes(r)["fill_color"]: pic.aes(r) for r in IDS}
    assert set(by_color) == set(colors.values())
    assert pic.aes("_legend_box_0")["stroke_color"] == "dimgray"
    matched = 0
    for box in legend_ids(pic, "box"):
        look = pic.aes(box)
        if look["fill_color"] in by_color:  # a color some region has
            assert look == by_color[look["fill_color"]]
            matched += 1
    assert matched >= 2


@pytest.mark.unit
def test_qualitative_squares_in_color_order_with_names():
    colors = scale_qualitative({"a": "west", "b": "east", "c": "north"}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend(labels={"east": "East"})))
    assert texts(pic) == ["East", "north", "west"]  # sorted, as the colors were given
    assert squares(pic) == [colors["b"], colors["c"], colors["a"]]


@pytest.mark.unit
def test_number_categories_sorted_by_value_with_labels_keyed_by_number():
    colors = scale_qualitative({"a": 10, "b": 2, "c": 1}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend(labels={2: "two"})))
    assert texts(pic) == ["1", "two", "10"]
    assert squares(pic) == [colors["c"], colors["b"], colors["a"]]


@pytest.mark.unit
def test_diverging_no_data_square_differs_from_the_midpoint():
    colors = scale_diverging({"a": -3.0, "b": 3.0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()))
    assert texts(pic)[-1] == "no data"
    assert squares(pic)[-1] == colors["c"] != squares(pic)[3]  # midpoint square


@pytest.mark.unit
def test_strip_runs_from_high_on_top_to_low():
    colors = scale_continuous({"a": 0.0, "b": 100.0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()))
    strip = squares(pic)
    assert len(strip) == 7 + 1  # and "no data" for c
    assert strip[0] == SEQUENTIAL_BLUE[-1] and strip[6] == SEQUENTIAL_BLUE[0]
    assert strip[7] == colors["c"]


@pytest.mark.unit
def test_diverging_strip_labels_the_midpoint():
    colors = scale_diverging({"a": -3.0, "b": 3.0, "c": 0.0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()))
    assert texts(pic) == ["3", "0", "-3"]
    strip = squares(pic)
    assert strip[0] == colors["b"] and strip[3] == colors["c"] and strip[6] == colors["a"]


# --- Labels ------------------------------------------------------------------


@pytest.mark.unit
@pytest.mark.parametrize(
    ("lo", "hi", "expected"),
    [
        (0, 100, ["100", "75", "50", "25", "0"]),
        (5.9, 7.2, ["7.2", "7.0", "6.5", "5.9"]),  # 6.0 would crowd 5.9
        (-3, 3, ["3", "2", "0", "-2", "-3"]),
        (553_000, 14_048_000, ["14,048,000", "10,000,000", "7,500,000", "5,000,000", "553,000"]),
    ],
)
def test_default_ticks(lo, hi, expected):
    colors = scale_continuous({"a": lo, "b": hi, "c": lo}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()))
    assert texts(pic) == expected  # top (high) to bottom (low)


@pytest.mark.unit
def test_labels_replace_the_default_ticks_at_their_values():
    colors = scale_continuous({"a": 0.0, "b": 10.0, "c": 5.0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend(labels={0: "none", 10: "all"})))
    assert texts(pic) == ["all", "none"]
    top, bottom = (pic._outline.regions[r][0] for r in legend_ids(pic, "label"))
    first, last = pic._outline.regions["_legend_box_0"][0], pic._outline.regions["_legend_box_6"][0]
    assert top.y == pytest.approx(first.y + first.height / 2)
    assert bottom.y == pytest.approx(last.y + last.height / 2)


@pytest.mark.unit
@pytest.mark.parametrize("no_data", [True, False])
def test_no_data_square_only_when_a_region_has_no_value(no_data):
    colors = scale_continuous({"a": 1.0, "b": 2.0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend(no_data=no_data)))
    assert ("no data" in texts(pic)) is no_data
    full = scale_continuous({"a": 1.0, "b": 2.0, "c": 3.0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=full, legend=Legend()))
    assert "no data" not in texts(pic)


@pytest.mark.unit
def test_title_is_drawn_above_the_entries():
    colors = scale_qualitative({"a": "x"}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend(title="Kind")))
    title = pic._outline.regions["_legend_title"][0]
    assert title.text == "Kind" and title.font_weight == "bold"
    assert title.y < pic._outline.regions["_legend_box_0"][0].y


# --- Placement (SC-003, FR-002, FR-007) ---------------------------------------


def _japan_population():
    import math

    pop = {r: 1_000_000.0 * (1 + int(r) % 7) for r in JAPAN.main_regions()}
    return scale_continuous({r: math.log10(v) for r, v in pop.items()}, list(JAPAN.main_regions()))


@pytest.mark.unit
@pytest.mark.parametrize("side", ["right", "bottom"])
def test_legend_is_outside_the_map_and_inside_the_drawing(side):
    colors = _japan_population()
    pic = StillLife(Map(JAPAN, fill_color=colors, legend=Legend(title="Population", side=side)))
    vx, vy, vw, vh = JAPAN.viewbox()
    nx, ny, nw, nh = pic._view_box
    legend = [
        e for r in pic._outline.regions if r.startswith("_legend") for e in pic._outline.regions[r]
    ]
    x0, y0, x1, y1 = bounds([e for e in legend if isinstance(e, Rect)])
    # Squares and labels' anchors lie beyond the map's own area, and inside the drawing
    if side == "right":
        assert x0 > vx + vw and nh >= vh
        # labels (start-anchored) fit, at the estimated 0.6 em per character
        for e in legend:
            if isinstance(e, Text):
                assert e.x + len(e.text) * 0.6 * e.font_size <= nx + nw
    else:
        assert y0 > vy + vh and nw >= vw
        assert ny + nh >= y1
    # Nothing of the map (regions, Okinawa's frame) reaches the legend
    mx, my, mw, mh = JAPAN.viewbox(padding=0)  # every region and frame
    mx1, my1 = mx + mw, my + mh
    assert (x0 > mx1) if side == "right" else (y0 > my1)


@pytest.mark.unit
def test_same_proportions_on_a_municipality_map():
    jp = pytest.importorskip("shinymapjp")
    osaka = jp.municipalities("27")
    colors_jp = _japan_population()
    colors_osaka = scale_qualitative({r: "x" for r in osaka.main_regions()}, list(osaka.regions))

    def share(outline, colors):
        pic = StillLife(Map(outline, fill_color=colors, legend=Legend()))
        size = pic._outline.regions["_legend_box_0"][0].width
        return size / max(outline.viewbox()[2:])

    assert share(osaka, colors_osaka) == pytest.approx(share(JAPAN, colors_jp), rel=1e-3)


@pytest.mark.unit
def test_bottom_grows_the_height_not_the_width():
    colors = scale_qualitative({"a": "x"}, IDS)
    vw, vh = 30, 10
    right = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()))._view_box
    bottom = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend(side="bottom")))._view_box
    assert right[2] > vw and right[3] == vh
    assert bottom[2] == vw and bottom[3] > vh


# --- Where it is given (FR-001, FR-008) ----------------------------------------


@pytest.mark.unit
def test_output_map_legend_reaches_the_payload_and_map_legend_replaces_it():
    first = scale_qualitative({"a": "x"}, IDS)
    second = scale_qualitative({"a": "x", "b": "y"}, IDS)
    output_map("_leg_out", OUTLINE, legend=Legend())
    static = settings_for("_leg_out")
    payload = _build_payload(Map(fill_color=first), static)
    assert set(payload["layers"]["annotation"]) == {
        "_legend_box_0",
        "_legend_label_0",
        "_legend_box_1",
        "_legend_label_1",
    }
    assert payload["aes"]["_legend_box_0"]["base"]["fill_color"] == first["a"]
    assert payload["regions"]["_legend_box_0"][0]["type"] == "rect"
    payload = _build_payload(Map(fill_color=second, legend=Legend(no_data=False)), static)
    labels = [
        payload["regions"][r][0]["text"]
        for r in payload["regions"]
        if r.startswith("_legend_label")
    ]
    assert labels == ["x", "y"]


@pytest.mark.unit
def test_output_map_legend_follows_each_redraw():
    output_map("_leg_redraw", OUTLINE, legend=Legend(title="Value"))
    static = settings_for("_leg_redraw")

    def drawn(colors):
        payload = _build_payload(Map(fill_color=colors), static)
        boxes = [r for r in payload["regions"] if r.startswith("_legend_box")]
        texts = [payload["regions"][r][0]["text"] for r in payload["regions"] if "label" in r]
        return [payload["aes"][r]["base"]["fill_color"] for r in boxes], texts

    small = scale_continuous({"a": 0.0, "b": 10.0, "c": 5.0}, IDS)
    large = scale_continuous({"a": 0.0, "b": 1000.0, "c": 5.0}, IDS)
    kinds = scale_qualitative({"a": "x", "b": "y", "c": "x"}, IDS)
    assert drawn(small)[1][0] == "10.0" and drawn(large)[1][0] == "1,000"
    assert drawn(kinds) == ([kinds["a"], kinds["b"]], ["x", "y"])
    with pytest.raises(ValueError, match="scale_\\* function"):
        _build_payload(Map(fill_color={"a": "red"}), static)


@pytest.mark.unit
@pytest.mark.parametrize(
    "copy",
    [
        dict,
        lambda c: {**c},
        lambda c: c | {"c": "red"},
        lambda c: c.copy(),
        lambda c: {k: v for k, v in c.items() if k in IDS},
    ],
    ids=["dict", "unpack", "or", "copy", "comprehension"],
)
def test_legend_says_a_dict_made_from_a_scale_loses_it(copy):
    output_map("_leg_plain_dict", OUTLINE, legend=Legend())
    colors = scale_continuous({"a": 0.0, "b": 10.0}, IDS)
    with pytest.raises(ValueError, match="loses the scale: pass the scale_\\* result itself"):
        _build_payload(Map(fill_color=copy(colors)), settings_for("_leg_plain_dict"))


@pytest.mark.unit
def test_stilllife_follows_output_map_legend():
    colors = scale_qualitative({"a": "x"}, IDS)
    output_map("_leg_follow", OUTLINE, legend=Legend())
    pic = StillLife(Map(fill_color=colors), map_id="_leg_follow")
    assert squares(pic)[0] == colors["a"]


@pytest.mark.unit
def test_maps_without_a_legend_are_unchanged():
    colors = scale_qualitative({"a": "x"}, IDS)
    output_map("_leg_none", OUTLINE)
    payload = _build_payload(Map(fill_color=colors), settings_for("_leg_none"))
    assert not any(r.startswith("_legend") for r in payload["regions"])
    assert "layers" not in payload
    assert payload["view_box"] == "0.0 0.0 30.0 10.0"


@pytest.mark.unit
def test_legend_regions_stay_out_of_the_map_regions_and_checks():
    colors = scale_qualitative({"a": "x"}, IDS)
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # #169's checks must not see the legend
        builder = Map(OUTLINE, value={"a": 1}, fill_color=colors, legend=Legend())
        pic = StillLife(builder, wash=default_wash)
    assert not any(r.startswith("_legend") for r in builder._regions)
    assert pic._value == {"a": 1}


@pytest.mark.unit
def test_indexed_display_does_not_recolor_squares():
    colors = scale_qualitative({"a": "x"}, IDS)
    output_map(
        "_leg_idx",
        OUTLINE,
        mode=Display(aes=aes.Indexed(fill_color=["black", "red"])),
        legend=Legend(),
    )
    pic = StillLife(Map(fill_color=colors), map_id="_leg_idx")
    assert squares(pic)[0] == colors["a"]


# --- Errors ------------------------------------------------------------------


@pytest.mark.unit
@pytest.mark.parametrize(
    ("make", "message"),
    [
        (lambda: Legend(side="left"), '"right" or "bottom"'),
        (lambda: Legend(labels="low"), "a list of texts"),
    ],
)
def test_errors(make, message):
    with pytest.raises(ValueError, match=message):
        make()


@pytest.mark.unit
@pytest.mark.parametrize(
    ("fill_color", "labels", "message"),
    [
        ({"a": "red"}, None, "color the map with a scale_\\* function"),
        (None, None, "color the map with a scale_\\* function"),
        (SCALES["continuous"], ["low", "high"], "dict from value"),
        (SCALES["continuous"], {99: "far"}, "outside the colors' range"),
        (SCALES["qualitative"], {"z": "Z"}, "categories the colors do not have"),
        (SCALES["qualitative"], {1: "Z"}, "categories the colors do not have: 1"),
        (SCALES["qualitative"], {"x": 1}, "dict from category"),
    ],
)
def test_errors_when_drawn(fill_color, labels, message):
    with pytest.raises(ValueError, match=message):
        StillLife(Map(OUTLINE, fill_color=fill_color, legend=Legend(labels=labels)))


@pytest.mark.unit
def test_two_different_scales_raise_with_a_legend_and_the_same_one_twice_does_not():
    first = scale_qualitative({"a": "x"}, ["a"])
    second = scale_qualitative({"b": "y"}, ["b"])
    two = Map(OUTLINE, fill_color=first, legend=Legend()).with_fill_color(second)
    with pytest.raises(ValueError, match="two different scale_\\* calls"):
        StillLife(two)
    output_map("_leg_two", OUTLINE, legend=Legend())
    with pytest.raises(ValueError, match="two different scale_\\* calls"):
        _build_payload(Map(fill_color=first).with_fill_color(second), settings_for("_leg_two"))
    builder = Map(OUTLINE, fill_color=first).with_fill_color(scale_qualitative({"a": "x"}, ["a"]))
    assert builder._scale == first.scale
    # A plain dict over the scale keeps the scale
    builder = Map(OUTLINE, fill_color=first).with_fill_color({"b": "red"})
    assert builder._scale == first.scale


@pytest.mark.unit
def test_two_different_scales_without_a_legend_draw_as_before():
    first = scale_qualitative({"a": "x"}, ["a"])
    second = scale_continuous({"b": 1.0, "c": 2.0}, ["b", "c"])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        pic = StillLife(Map(OUTLINE, fill_color=first).with_fill_color(second))
        output_map("_leg_two_none", OUTLINE)
        payload = _build_payload(
            Map(fill_color=first).with_fill_color(second), settings_for("_leg_two_none")
        )
    assert [pic.aes(r)["fill_color"] for r in IDS] == [first["a"], second["b"], second["c"]]
    assert not any(r.startswith("_legend") for r in payload["regions"])


@pytest.mark.unit
def test_legend_ids_never_collide_with_the_outlines():
    taken = Outline.from_dict(
        {"a": "M 0 0 L 1 1 Z", "_legend_x": "M 0 0 L 1 0 Z", "__legend_y": "M 1 0 L 1 1 Z"}
    )
    colors = scale_qualitative({"a": "x"}, ["a"])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        pic = StillLife(Map(taken, fill_color=colors, legend=Legend(title="Kind")))
        output_map("_leg_taken", taken, legend=Legend(title="Kind"))
        payload = _build_payload(Map(fill_color=colors), settings_for("_leg_taken"))
    for regions in (pic._outline.regions, payload["regions"]):
        added = set(regions) - {"a", "_legend_x", "__legend_y"}
        assert "___legend_box_0" in added and "___legend_title" in added
        assert all(r.startswith("___legend_") for r in added)
    for rid in ("a", "_legend_x", "__legend_y"):
        assert pic._outline.regions[rid] == taken.regions[rid]
    assert pic.aes("a")["fill_color"] == colors["a"]
    assert pic.aes("___legend_box_0")["fill_color"] == colors["a"]


@pytest.mark.unit
def test_outline_with_legend_ids_draws_as_before_without_a_legend():
    taken = Outline.from_dict({"a": "M 0 0 L 1 1 Z", "_legend_x": "M 0 0 L 1 0 Z"})
    colors = scale_qualitative({"a": "x"}, ["a"])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        pic = StillLife(Map(taken, fill_color=colors))
        output_map("_leg_taken_none", taken)
        payload = _build_payload(Map(fill_color=colors), settings_for("_leg_taken_none"))
    assert set(pic._outline.regions) == set(payload["regions"]) == {"a", "_legend_x"}
    assert pic.aes("a")["fill_color"] == colors["a"]


@pytest.mark.unit
def test_scale_results_are_still_dicts():
    colors = SCALES["continuous"]
    assert isinstance(colors, dict) and dict(colors) == {**colors}
    assert colors == {"a": SEQUENTIAL_BLUE[0], "b": SEQUENTIAL_BLUE[-1], "c": colors["c"]}


# --- Input maps (T002) ---------------------------------------------------------

app_legend_input = create_app_fixture("apps/app_legend_input.py")


@pytest.mark.integration
def test_legend_regions_never_reach_the_input_value(page, app_legend_input):
    page.goto(app_legend_input.url)
    for map_id in ("single", "count"):
        page.wait_for_selector(f"#{map_id} svg text", state="attached", timeout=10000)
    page.wait_for_timeout(1500)

    def click(map_id, index):
        page.evaluate(
            f"() => document.querySelectorAll('#{map_id} svg > g')[1]"
            f".querySelectorAll('path')[{index}]"
            ".dispatchEvent(new MouseEvent('click', {bubbles: true}))"
        )
        page.wait_for_timeout(400)

    for map_id in ("single", "count"):
        click(map_id, 0)
        click(map_id, 1)  # Single replaces a by b
    assert page.locator("#values").inner_text() == (
        "single=[('a', 0), ('b', 1)] count=[('a', 1), ('b', 1)]"
    )
    # the legend is drawn but not clickable
    assert page.locator("#count svg rect").count() == 3


# --- Mode legends (T002, US3) --------------------------------------------------

INDEXED3 = aes.Indexed(fill_color=["white", "gold", "tomato"], stroke_width=[1, 2, 3])


def mode_legend(mode, legend=None, look=None):
    look = look if look is not None else aes.ByState(select=aes.Shape(fill_color="steelblue"))
    pic = StillLife(default_wash.build(OUTLINE, mode=mode, aes=look, legend=legend or Legend()))
    return pic, texts(pic)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("mode", "labels"),
    [
        (Count(aes=INDEXED3), ["0", "1", "≥ 2"]),
        (Count(), ["0", "≥ 1"]),
        (Count(max_count=2), ["0", "1", "≥ 2"]),
        (Cycle(n=3, aes=INDEXED3), ["0", "1", "2"]),
        (Multiple(), ["not selected", "selected"]),
        (Single(), ["not selected", "selected"]),
        (Display(aes=INDEXED3), ["0", "1", "2"]),
    ],
)
def test_one_square_per_value_drawn_as_a_region_with_that_value(mode, labels):
    pic, shown = mode_legend(mode)
    assert shown == labels
    # SC-002: each square looks like region "a" with that value (selection layered on)
    for i, value in enumerate(range(len(labels))):
        region = StillLife(
            default_wash.build(
                OUTLINE,
                mode=mode,
                aes=aes.ByState(select=aes.Shape(fill_color="steelblue")),
                value={"a": value},
            )
        )
        assert pic.aes(f"_legend_box_{i}") == region.aes("a")


@pytest.mark.unit
def test_cycle_names_replace_the_numbers():
    mode = Cycle(n=3, aes=INDEXED3)
    _, shown = mode_legend(mode, Legend(labels=["never", "want to", "been"]))
    assert shown == ["never", "want to", "been"]
    _, shown = mode_legend(mode, Legend(labels=["never"]))  # the rest keep their numbers
    assert shown == ["never", "1", "2"]


@pytest.mark.unit
def test_input_map_with_a_legend_draws_it_in_the_annotation_layer():
    import html
    import json
    import re

    tags = input_map("_leg_in", OUTLINE, Cycle(n=3, aes=INDEXED3), legend=Legend())
    props = json.loads(html.unescape(re.search(r'data-shinymap-props="([^"]*)"', str(tags))[1]))
    assert props["layers"]["annotation"] == [
        *(f"_legend_box_{i}" for i in range(3)),
        *(f"_legend_label_{i}" for i in range(3)),
    ]
    assert props["view_box"] != "0 0 30 10"
    assert props["aes"]["_legend_box_1"]["base"]["fill_color"] == "gold"
    assert "_legend_box_0" not in (props.get("value") or {})


@pytest.mark.unit
@pytest.mark.parametrize(
    ("make", "message"),
    [
        (lambda: mode_legend(Display()), "Display\\(aes=aes.Indexed"),
        (
            lambda: mode_legend(Cycle(n=2), Legend(labels=["a", "b", "c"])),
            "3 names, but the mode has 2",
        ),
        (lambda: mode_legend(Cycle(n=2), Legend(labels={0: "never"})), "list of names"),
        (lambda: StillLife(Map(OUTLINE, legend=Legend())), "or give the mode an aes.Indexed"),
        (
            lambda: mode_legend(Count(aes=aes.ByGroup(a=INDEXED3))),
            "differs by group",
        ),
    ],
)
def test_mode_legend_errors(make, message):
    with pytest.raises(ValueError, match=message):
        make()


# --- Spec review fixes --------------------------------------------------------


@pytest.mark.unit
def test_all_zero_counts_map_and_legend_show_count_0s_color():
    colors = scale_sequential({"a": 0}, IDS)
    pic = StillLife(Map(OUTLINE, fill_color=colors, legend=Legend()))
    assert [pic.aes(r)["fill_color"] for r in IDS] == [SEQUENTIAL_BLUE[0]] * 3
    assert squares(pic) == [SEQUENTIAL_BLUE[0]]
    assert texts(pic) == ["0"]  # nothing is missing, so no "no data" square


@pytest.mark.unit
def test_diverging_midpoint_takes_the_middle_color_on_map_and_legend():
    mid = "#f3f4f6"
    flat = scale_diverging({"a": 0.0, "b": 0.0, "c": 0.0}, IDS, mid_color=mid)
    pic = StillLife(Map(OUTLINE, fill_color=flat, legend=Legend()))
    assert [pic.aes(r)["fill_color"] for r in IDS] == [mid] * 3
    assert squares(pic) == [mid]
    # Nothing below the midpoint: a region at the midpoint is still the middle color
    high_only = scale_diverging({"a": 0.0, "b": 5.0, "c": 10.0}, IDS, mid_color=mid)
    assert high_only["a"] == mid


@pytest.mark.unit
def test_with_fill_color_on_a_wash_build_reaches_stilllife():
    """#236: StillLife draws colors added after Wash.build(), as for Map()."""
    o = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z", "b": "M 0 0 L 0 10 L 10 10 Z"})
    built = StillLife(default_wash.build(o).with_fill_color({"a": "tomato"}))
    mapped = StillLife(Map(o, fill_color={"a": "tomato"}))
    assert built.aes("a")["fill_color"] == mapped.aes("a")["fill_color"] == "tomato"
    assert built.aes("b") == mapped.aes("b")
    # With a legend, the squares are the colors the map shows
    colors = scale_qualitative({"a": "x", "b": "y", "c": "y"}, IDS)
    pic = StillLife(default_wash.build(OUTLINE, legend=Legend()).with_fill_color(colors))
    assert [pic.aes(r)["fill_color"] for r in IDS] == [colors[r] for r in IDS]
    assert squares(pic) == [colors["a"], colors["b"]]


@pytest.mark.unit
def test_one_scale_over_parts_of_the_map_is_one_scale():
    cats = {"a": "x", "b": None, "c": "y"}
    first, rest = scale_qualitative(cats, ["a"]), scale_qualitative(cats, ["b", "c"])
    assert first.scale.neutral_used != rest.scale.neutral_used
    pic = StillLife(Map(OUTLINE, legend=Legend()).with_fill_color(first).with_fill_color(rest))
    # "no data" shows, since one part has a region without a category
    assert texts(pic) == ["x", "y", "no data"]
