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

    id = "_fake_session"

    def _send_message_sync(self, message):
        self.sent.append(message["custom"]["shinymap-update"])

    def root_scope(self):
        return self

    def on_ended(self, fn):
        pass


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
    _registry._session.pop(FakeSession.id, None)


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
    with pytest.raises(
        ValueError,
        match=r"return Map\(outline, aes=\.\.\., fill_color=\.\.\.\) from its @render_map",
    ):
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


def test_output_map_outline_points_to_render_map(send):
    output_map("_up_output_outline", OUTLINE)
    with pytest.raises(ValueError, match=r"@render_map"):
        send("_up_output_outline", outline=OUTLINE)


# --- outline= ---------------------------------------------------------------

OTHER = Outline.from_dict(
    {
        "c": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
        "d": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
        "_metadata": {"viewBox": "0 0 100 60"},
    }
)


def test_outline_starts_labels_and_selection_over(send):
    input_map("_up_outline", OUTLINE, mode="multiple", value={"a": 1}, tooltips={"a": "A"})
    with pytest.warns(UserWarning, match=r"input_map\(tooltips=\) names a region .*'a'"):
        updates = send("_up_outline", outline=OTHER)
    assert updates["region_order"] == ["c", "d"]
    assert updates["view_box"] == " ".join(str(v) for v in OTHER.viewbox())
    assert updates["value"] == {}  # value={"a": 1} was given to input_map, not the mode
    assert updates["tooltips"] == {"a": "A"}  # input_map's; the map ignores 'a'
    same = input_map("_up_outline_same", OTHER, mode="multiple")
    _registry._page.pop("_up_outline_same")
    assert updates["aes"] == initial_aes(same)


def test_outline_with_its_own_labels(send):
    input_map(
        "_up_outline_aes",
        OUTLINE,
        mode="single",
        aes=aes.ByGroup(a=aes.Shape(fill_color="gold")),
    )
    with pytest.warns(UserWarning, match=r"input_map\(aes=\) names a region .*'a'"):
        updates = send(
            "_up_outline_aes",
            outline=OTHER,
            fill_color={"c": "tomato"},
            tooltips={"c": "C"},
            value={"d": 1},
        )
    assert updates["tooltips"] == {"c": "C"}
    assert updates["value"] == {"d": 1}
    assert updates["aes"]["c"]["base"]["fill_color"] == "tomato"


def test_mode_selection_on_the_new_outline(send):
    from shinymap.mode import Multiple

    input_map("_up_outline_mode", OUTLINE, mode=Multiple(selected=["a"]))
    with pytest.warns(UserWarning, match=r"Multiple\(selected=\) names a region .*'a'"):
        updates = send("_up_outline_mode", outline=OTHER)
    assert updates["value"] == {}


def test_outline_needs_an_input_map(send):
    with pytest.raises(ValueError, match="no input_map with this ID"):
        send("_up_outline_none", outline=OTHER)


def test_a_new_outline_stays_for_later_updates():
    """In a session, fill_color= after outline= names the new regions."""
    import concurrent.futures

    from shiny import App, reactive, ui

    testserver = pytest.importorskip("shiny.testserver")
    sent = []
    app_ui = ui.page_fluid(input_map("_up_session", OUTLINE, mode="multiple"))

    def server(input, output, session):
        send = session._send_message_sync

        def keep(message):
            if "shinymap-update" in message.get("custom", {}):
                sent.append(message["custom"]["shinymap-update"])
            else:
                send(message)

        session._send_message_sync = keep

        @reactive.effect
        @reactive.event(input.step)
        def _():
            if input.step() == 1:
                update_map("_up_session", outline=OTHER)
            else:
                update_map("_up_session", fill_color={"c": "tomato"})

    app = App(app_ui, server)
    key = next(reversed(_registry._page["_up_session"]))

    def run():
        with testserver.TestServerSession(app) as ts:
            ts.set_inputs(**{_registry.key_input_id("_up_session"): key, "step": 1})
            ts.set_inputs(step=2)

    try:
        # shiny.testserver runs its own event loop: keep it off Playwright's thread
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(run).result()
    finally:
        _registry._page.pop("_up_session", None)
    assert sent[0]["updates"]["region_order"] == ["c", "d"]
    assert sent[1]["updates"]["aes"]["c"]["base"]["fill_color"] == "tomato"
