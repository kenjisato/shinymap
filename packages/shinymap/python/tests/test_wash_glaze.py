"""Wash() starts blank; wash.glaze() starts from a wash (#170)."""

import pytest

from shinymap import StillLife, Wash, aes, default_wash
from shinymap.outline import Outline
from shinymap.payload import build_aes_payload
from shinymap.relative import PARENT

OUTLINE = Outline.from_dict(
    {
        "a": "M0 0 L10 0 L10 10 Z",
        "b": "M20 0 L30 0 L30 10 Z",
        "line": "M0 20 L50 20",
    }
).path_as_line("line")

ALICEBLUE = aes.Shape(fill_color="aliceblue")


def payload(wash, aes_value=None):
    return build_aes_payload(wash.config.apply(aes_value, OUTLINE), OUTLINE)


def look(wash, region="a", *, value=None, hovered=None):
    pic = StillLife(wash.build(OUTLINE, value=value), hovered=hovered)
    return pic.aes(region, is_hovered=hovered == region) if hovered else pic.aes(region)


# --- Wash() starts blank ---------------------------------------------------------


@pytest.mark.unit
def test_blank_wash_has_no_select_or_hover_look():
    p = payload(Wash(shape=ALICEBLUE, line=aes.Line(stroke_color="gray")))
    for key in ("__all", "__shape", "__line"):
        assert p[key]["select"] is None
        # Sent as null: the browser uses its own hover only when the key is absent
        assert "hover" in p[key] and p[key]["hover"] is None


@pytest.mark.unit
def test_blank_wash_draws_selected_and_hovered_like_the_rest():
    wash = Wash(shape=ALICEBLUE)
    plain = look(wash)
    assert look(wash, value={"a": 1}) == plain
    assert look(wash, hovered="a") == plain
    svg = StillLife(wash.build(OUTLINE, value={"a": 1}), hovered="b").to_svg()
    assert svg.count("<path") == 3  # the three regions, no overlays


@pytest.mark.unit
def test_blank_wash_kind_left_out_has_no_states():
    p = payload(Wash(shape=ALICEBLUE))
    assert p["__text"]["select"] is None and p["__text"]["hover"] is None


@pytest.mark.unit
def test_blank_wash_states_it_sets_are_kept():
    wash = Wash(
        shape=aes.ByState(
            base=ALICEBLUE,
            select=aes.Shape(fill_color="gold"),
            hover=aes.Shape(stroke_color="black"),
        )
    )
    assert look(wash, value={"a": 1})["fill_color"] == "gold"
    assert look(wash, hovered="a")["stroke_color"] == "black"


@pytest.mark.unit
def test_blank_wash_accepts_none_states():
    wash = Wash(shape=aes.ByState(base=ALICEBLUE, select=None, hover=None))
    assert payload(wash) == payload(Wash(shape=ALICEBLUE))


# --- glaze() starts from a wash ---------------------------------------------------


@pytest.mark.unit
def test_glaze_keeps_the_default_select_and_hover():
    wash = default_wash.glaze(shape=ALICEBLUE)
    p, d = payload(wash), payload(default_wash)
    assert p["__shape"]["base"]["fill_color"] == "aliceblue"
    # Base properties it does not set come from the default wash, not the built-in ones
    assert p["__shape"]["base"]["stroke_color"] == d["__shape"]["base"]["stroke_color"]
    assert p["__shape"]["base"]["stroke_width"] == d["__shape"]["base"]["stroke_width"]
    assert p["__shape"]["select"] == d["__shape"]["select"]
    assert p["__shape"]["hover"] == d["__shape"]["hover"]
    # Kinds it leaves out are kept as they are
    assert p["__line"] == d["__line"]
    assert p["__text"] == d["__text"]


@pytest.mark.unit
def test_glaze_draws_the_default_overlays():
    wash = default_wash.glaze(shape=ALICEBLUE)
    selected = look(wash, value={"a": 1})
    assert selected["fill_color"] == look(default_wash, value={"a": 1})["fill_color"]
    assert look(wash, hovered="a") != look(wash)
    svg = StillLife(wash.build(OUTLINE, value={"a": 1}), hovered="b").to_svg()
    assert svg.count("<path") == 5  # three regions, the selection and the hover overlay


@pytest.mark.unit
def test_glaze_layers_a_state_property_by_property():
    wash = default_wash.glaze(shape=aes.ByState(select=aes.Shape(fill_color="gold")))
    select = payload(wash)["__shape"]["select"]
    default_select = payload(default_wash)["__shape"]["select"]
    assert select["fill_color"] == "gold"
    assert select["stroke_color"] == default_select["stroke_color"]
    assert select["stroke_width"] == default_select["stroke_width"]


@pytest.mark.unit
def test_glaze_keeps_parent_expressions_relative():
    wash = default_wash.glaze(
        shape=aes.ByState(hover=aes.Shape(stroke_width=PARENT.stroke_width + 2))
    )
    hover = wash.config.get_by_state_for_kind("shape").hover
    assert hover.stroke_width == PARENT.stroke_width + 2
    assert (
        hover.stroke_color == default_wash.config.get_by_state_for_kind("shape").hover.stroke_color
    )


@pytest.mark.unit
def test_glaze_none_turns_a_state_off():
    wash = default_wash.glaze(shape=aes.ByState(select=None, hover=None))
    p = payload(wash)["__shape"]
    assert p["select"] is None and p["hover"] is None
    assert p["base"] == payload(default_wash)["__shape"]["base"]


@pytest.mark.unit
def test_glaze_returns_a_new_wash_and_chains():
    before = payload(default_wash)
    first = default_wash.glaze(shape=ALICEBLUE)
    second = first.glaze(line=aes.Line(stroke_color="gray"))
    assert payload(default_wash) == before
    p = payload(second)
    assert p["__shape"]["base"]["fill_color"] == "aliceblue"
    assert p["__line"]["base"]["stroke_color"] == "gray"
    assert p["__shape"]["select"] == before["__shape"]["select"]


@pytest.mark.unit
def test_glaze_on_a_blank_wash_stays_blank():
    wash = Wash(shape=ALICEBLUE).glaze(shape={"stroke_color": "gray"})
    p = payload(wash)["__shape"]
    assert (p["base"]["fill_color"], p["base"]["stroke_color"]) == ("aliceblue", "gray")
    assert p["select"] is None and p["hover"] is None


# --- default_wash keeps its look -----------------------------------------------------


@pytest.mark.unit
def test_default_wash_payload():
    """Pin default_wash's look: Wash() no longer fills in a hover for it."""
    p = payload(default_wash)
    shape_base = {"fill_color": "#e2e8f0", "stroke_color": "#94a3b8", "stroke_width": 0.5}
    shape_select = {"fill_color": "#bfdbfe", "stroke_color": "#1e40af", "stroke_width": 1}
    shape_hover = {
        "stroke_color": "#475569",
        "stroke_width": {
            "__relative__": True,
            "property": "stroke_width",
            "operator": "+",
            "operand": 0.5,
        },
    }
    for key in ("__all", "__shape"):
        assert p[key] == {"base": shape_base, "select": shape_select, "hover": shape_hover}
    assert p["__line"]["base"] == {
        "stroke_color": "#94a3b8",
        "stroke_width": 0.5,
        "fill_color": None,
    }
    assert p["__line"]["select"] is None
    assert p["__line"]["hover"]["stroke_width"] == {
        "__relative__": True,
        "property": "stroke_width",
        "operator": "+",
        "operand": 1,
    }
    assert p["__text"]["base"]["fill_color"] == "#1e293b"
    assert p["__text"]["select"] is None and p["__text"]["hover"] is None


# --- None draws, it does not hide (#260) -------------------------------------------


@pytest.mark.unit
@pytest.mark.parametrize(
    "wash",
    [Wash(shape=None), Wash(shape=aes.ByState(base=None)), default_wash.glaze(shape=None)],
    ids=["Wash(shape=None)", "ByState(base=None)", "glaze(shape=None)"],
)
def test_none_gives_what_a_blank_wash_gives(wash):
    blank = Wash()
    assert look(wash) == look(blank)
    assert look(wash, value={"a": 1}, hovered="a") == look(blank, value={"a": 1}, hovered="a")


@pytest.mark.unit
def test_glaze_base_none_keeps_select_and_hover():
    wash = default_wash.glaze(shape=aes.ByState(base=None))
    assert look(wash) == look(Wash())
    selected = look(wash, value={"a": 1})
    assert selected["fill_color"] == look(default_wash, value={"a": 1})["fill_color"]
