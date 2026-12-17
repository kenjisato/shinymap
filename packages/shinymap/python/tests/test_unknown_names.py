"""Names the map does not have (#169).

Names fixed at startup (input_map / output_map arguments) raise ValueError;
names in a drawn Map() warn and are ignored, and the map still draws.
"""

import warnings

import pytest

from shinymap import Map, StillLife, Wash, aes, input_map, output_map, swatches
from shinymap.mode import Count, Display, Multiple, Single
from shinymap.outline import Outline

OUTLINE = Outline.from_dict(
    {
        "tokyo": "M 0 0 L 10 0 L 10 10 Z",
        "osaka": "M 0 0 L 0 10 L 10 10 Z",
        "_border": "M 0 0 L 10 10",
        "_metadata": {"groups": {"kanto": ["tokyo"]}},
    }
)
RED = aes.Shape(fill_color="red")
INDEXED = aes.Indexed(fill_color=["white", "red"])


@pytest.fixture(autouse=True)
def _clear_registry():
    yield
    from shinymap.uicore._registry import _static_map_params

    for key in [k for k in _static_map_params if k.startswith("_unk_")]:
        del _static_map_params[key]


# --- Startup: input_map / output_map raise -----------------------------------


@pytest.mark.unit
@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        (
            {"tooltips": {"tokio": "Tokyo", "kyto": "Kyoto"}},
            'input_map("pref"): tooltips= names regions that are not in the map: '
            "'tokio', 'kyto'. See outline.regions for the region IDs.",
        ),
        ({"value": {"tokio": 1}}, "value= names a region that is not in the map: 'tokio'."),
        ({"mode": Single(selected="tokio")}, "Single(selected=) names a region"),
        ({"mode": Multiple(selected=["tokio"])}, "Multiple(selected=) names a region"),
        (
            {"aes": aes.ByGroup(kantoo=RED)},
            "aes= names a region or group that is not in the map: 'kantoo'. "
            "See outline.regions for the region IDs and outline.groups() for the group names.",
        ),
        (
            {"mode": Count(aes=aes.ByGroup(kantoo=INDEXED))},
            "Count(aes=) names a region or group that is not in the map: 'kantoo'.",
        ),
        (
            {"layers": {"overlayy": ["_border"]}},
            "layers= names a layer that shinymap does not have: 'overlayy'. "
            "The layers are underlay, overlay, annotation and hidden.",
        ),
        (
            {"layers": {"overlay": ["_bordr"]}},
            "layers={\"overlay\": ...} names a region or group that is not in the map: '_bordr'.",
        ),
    ],
)
def test_input_map_raises(kwargs, message):
    kwargs = {"mode": "single", **kwargs}
    with pytest.raises(ValueError) as err:
        input_map("pref", OUTLINE, **kwargs)
    assert message in str(err.value)


@pytest.mark.unit
def test_lists_five_names_then_counts_the_rest():
    tooltips = {f"x{i}": "" for i in range(8)}
    with pytest.raises(ValueError, match=r"'x4' and 3 more\."):
        input_map("pref", OUTLINE, "single", tooltips=tooltips)


@pytest.mark.unit
def test_wash_input_map_raises():
    with pytest.raises(ValueError, match=r'^input_map\("pref"\): tooltips='):
        Wash().input_map("pref", OUTLINE, "single", tooltips={"tokio": "Tokyo"})


@pytest.mark.unit
def test_plural_layer_key_keeps_its_error():
    with pytest.raises(ValueError, match="rename 'overlays' to 'overlay'"):
        input_map("pref", OUTLINE, "single", layers={"overlays": ["_border"]})


@pytest.mark.unit
def test_output_map_with_outline_raises():
    with pytest.raises(ValueError, match=r'^output_map\("_unk_a"\): tooltips='):
        output_map("_unk_a", OUTLINE, tooltips={"tokio": "Tokyo"})
    with pytest.raises(ValueError, match=r"Display\(aes=\) names a region or group"):
        output_map("_unk_b", OUTLINE, mode=Display(aes=aes.ByGroup(kantoo=INDEXED)))


@pytest.mark.unit
def test_output_map_without_outline_raises_at_first_draw():
    output_map("_unk_c", tooltips={"tokio": "Tokyo"}, layers={"overlay": ["_bordr"]})
    with pytest.raises(ValueError) as err:
        StillLife(Map(OUTLINE), map_id="_unk_c")
    lines = str(err.value).splitlines()
    assert lines[0].startswith('output_map("_unk_c"): tooltips= names a region')
    assert lines[1].startswith('output_map("_unk_c"): layers={"overlay": ...} names a region')


@pytest.mark.unit
def test_valid_names_do_not_raise():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        input_map(
            "pref",
            OUTLINE,
            Single(selected="tokyo", aes=aes.ByGroup(kanto=INDEXED)),
            tooltips={"tokyo": "Tokyo", "_border": "border"},
            value={"osaka": 1},
            aes=aes.ByGroup(__all=RED, __shape=RED, __line=RED, __text=RED, kanto=RED, osaka=RED),
            layers={"overlay": ["_border"], "hidden": ["kanto"]},
        )
        output_map("_unk_d", OUTLINE, tooltips={"tokyo": "Tokyo"}, aes=aes.ByGroup(kanto=RED))


# --- Draw time: Map() in StillLife and Wash.build warn ----------------------


@pytest.mark.unit
def test_map_value_warns_and_still_draws():
    with pytest.warns(UserWarning) as record:
        svg = StillLife(Map(OUTLINE, value={"tokyo": 1, "hokkaido": 1, "aomori": 1})).to_svg()
    assert svg.startswith("<svg")
    assert str(record[0].message) == (
        "StillLife: Map(value=) names regions that are not in the map: 'hokkaido', 'aomori'. "
        "The map ignores them. To pass only the map's regions: "
        "{k: v for k, v in data.items() if k in outline.regions}"
    )
    assert record[0].filename == __file__


@pytest.mark.unit
def test_map_fill_color_warns_once_under_its_own_name():
    with pytest.warns(UserWarning) as record:
        StillLife(Map(OUTLINE, fill_color={"tokio": "red"}))
    assert len(record) == 1
    message = str(record[0].message)
    assert "Map(fill_color=) names a region that is not in the map: 'tokio'." in message
    assert "Map(aes=)" not in message


@pytest.mark.unit
@pytest.mark.parametrize(
    ("builder", "message"),
    [
        (Map(OUTLINE, tooltips={"tokio": ""}), "Map(tooltips=) names a region"),
        (Map(OUTLINE, aes=aes.ByGroup(kantoo=RED)), "Map(aes=) names a region or group"),
        (Map(OUTLINE, layers={"overlayy": ["_border"]}), "Map(layers=) names a layer"),
    ],
)
def test_other_map_arguments_warn(builder, message):
    with pytest.warns(UserWarning, match=message.replace("(", r"\(").replace(")", r"\)")):
        StillLife(builder)


@pytest.mark.unit
def test_wash_build_warns():
    with pytest.warns(UserWarning, match=r"^Wash\.build: value= names a region"):
        builder = Wash().build(OUTLINE, value={"tokio": 1})
    assert StillLife(builder).to_svg().startswith("<svg")


@pytest.mark.unit
def test_swatches_do_not_warn_about_the_users_region_names():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        swatches("single", aes=aes.ByGroup(tokyo=RED)).to_svg()


@pytest.mark.unit
def test_valid_map_names_do_not_warn():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        StillLife(
            Map(
                OUTLINE,
                value={"tokyo": 1},
                fill_color={"osaka": "red"},
                aes=aes.ByGroup(kanto=RED),
                layers={"overlay": ["_border"]},
            )
        ).to_svg()
