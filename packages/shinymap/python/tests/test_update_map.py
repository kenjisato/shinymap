"""update_map(aes=, fill_color=) repaints an input_map through its own aes and wash (#155)."""

import html
import json
import re

import pytest

from shinymap import Legend, Outline, Wash, aes, input_map, output_map, update_map
from shinymap.uicore import _registry

pytestmark = pytest.mark.unit

OUTLINE = Outline.from_dict(
    {
        "a": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
        "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
        "_metadata": {"viewBox": "0 0 100 50"},
    }
)


class FakeSession:
    """Collects the messages update_map sends."""

    def __init__(self):
        self.sent = []

    def _send_message_sync(self, message):
        self.sent.append(message["custom"]["shinymap-update"])


@pytest.fixture
def send():
    """update_map with a fake session; returns the updates it sent (None if nothing)."""
    ids = []

    def call(id, **kwargs):
        ids.append(id)
        session = FakeSession()
        update_map(id, session=session, **kwargs)
        return session.sent[0]["updates"] if session.sent else None

    yield call
    for id in ids:
        _registry._page.pop(id, None)


def initial_aes(tags):
    """The aes payload an input_map's HTML carries."""
    props = re.search(r'data-shinymap-props="([^"]*)"', str(tags)).group(1)
    return json.loads(html.unescape(props))["aes"]


def base(updates, region, key="fill_color"):
    return updates["aes"][region]["base"][key]


def test_fill_color_is_layered_over_the_maps_aes(send):
    input_map(
        "_up_layer",
        OUTLINE,
        mode="multiple",
        aes=aes.ByGroup(__all=aes.Shape(stroke_color="navy"), b=aes.Shape(fill_color="plum")),
    )
    updates = send("_up_layer", fill_color={"a": "gold"})
    assert base(updates, "a") == "gold"
    assert base(updates, "a", "stroke_color") == "navy"  # the map's own aes stays
    assert base(updates, "b") == "plum"
    assert "value" not in updates  # the user's selection stays


def test_an_update_replaces_the_previous_update(send):
    input_map("_up_replace", OUTLINE, mode="multiple")
    first = send("_up_replace", fill_color={"a": "gold", "b": "tomato"})
    second = send("_up_replace", fill_color={"a": "skyblue"})
    assert base(first, "b") == "tomato"
    # As if the map were given only the second update: b is back to the wash's color
    same = input_map(
        "_up_same", OUTLINE, mode="multiple", aes=aes.ByGroup(a=aes.Shape(fill_color="skyblue"))
    )
    _registry._page.pop("_up_same")
    assert second["aes"] == initial_aes(same)


def test_resolved_through_the_maps_wash(send):
    wash = Wash(shape=aes.ByState(base=aes.Shape(fill_color="lavender", stroke_color="gray")))
    wash.input_map("_up_wash", OUTLINE, mode="single")
    gold = aes.ByGroup(a=aes.Shape(fill_color="gold"))
    updates = send("_up_wash", aes=gold)
    same = wash.input_map("_up_wash_same", OUTLINE, mode="single", aes=gold)
    _registry._page.pop("_up_wash_same")
    assert updates["aes"] == initial_aes(same)
    assert updates["aes"]["__all"]["base"]["fill_color"] == "lavender"


def test_fill_color_wins_over_aes(send):
    input_map("_up_both", OUTLINE, mode="single")
    updates = send(
        "_up_both",
        aes=aes.ByGroup(a=aes.Shape(fill_color="tomato", stroke_width=3)),
        fill_color={"a": "gold"},
    )
    assert base(updates, "a") == "gold"
    assert base(updates, "a", "stroke_width") == 3


def test_the_legend_is_repainted(send):
    honeydew = aes.ByState(base=aes.Shape(fill_color="honeydew"))
    input_map("_up_legend", OUTLINE, mode="multiple", legend=Legend())
    updates = send("_up_legend", aes=honeydew)
    same = input_map("_up_legend_same", OUTLINE, mode="multiple", legend=Legend(), aes=honeydew)
    _registry._page.pop("_up_legend_same")
    assert updates["aes"] == initial_aes(same)
    assert set(updates["aes"]) - set(initial_aes(input_map("_up_plain", OUTLINE, mode="multiple")))
    _registry._page.pop("_up_plain")


def test_tooltips_only_keeps_the_look(send):
    input_map("_up_tips", OUTLINE, mode="single")
    assert send("_up_tips", tooltips={"a": "A"}) == {"tooltips": {"a": "A"}}


def test_unknown_names_warn(send):
    input_map("_up_names", OUTLINE, mode="single")
    with pytest.warns(UserWarning, match=r"update_map\(fill_color=\) names a region .*'zz'"):
        send("_up_names", fill_color={"zz": "gold"})


def test_output_map_points_to_render_map(send):
    output_map("_up_output", OUTLINE)
    with pytest.raises(ValueError, match=r"return Map\(aes=\.\.\.\) or Map\(fill_color=\.\.\.\)"):
        send("_up_output", fill_color={"a": "gold"})


def test_output_map_tooltips_still_work(send):
    output_map("_up_output_tips", OUTLINE)
    assert send("_up_output_tips", tooltips={"a": "A"}) == {"tooltips": {"a": "A"}}


def test_unknown_id(send):
    with pytest.raises(ValueError, match="no input_map with this ID"):
        send("_up_nothing", fill_color={"a": "gold"})


def test_input_map_puts_its_page_key_in_the_page():
    tags = str(input_map("_up_key", OUTLINE, mode="single"))
    assert f'data-shinymap-key-input="{_registry.key_input_id("_up_key")}"' in tags
    assert _registry._pop_page_settings("_up_key")["kind"] == "input"
