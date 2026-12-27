"""output_map()'s settings stay with their session or page (#71).

Two sessions served by one process must never draw with each other's output_map()
settings. Session tests run real Shiny sessions in process (shiny.testserver).
"""

import concurrent.futures
import functools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from shinymap import Map, Outline, StillLife, Wash, aes, output_map
from shinymap.mode import Display
from shinymap.uicore import _registry
from shinymap.uicore._registry import key_input_id, settings_key

pytestmark = pytest.mark.unit

testserver = pytest.importorskip("shiny.testserver")
TestServerSession = testserver.TestServerSession


def in_own_thread(test):
    """Run a test on a fresh thread.

    shiny.testserver drives its own event loop and refuses to start inside a running
    one, which Playwright's sync API leaves on the main thread when other tests use it.
    """

    @functools.wraps(test)
    def run(*args, **kwargs):
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(test, *args, **kwargs).result()

    return run


APPS = Path(__file__).parent / "apps"
OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})


def map_json(ts) -> str:
    """The value the session's `result` output sent, as JSON text."""
    return json.dumps(ts.get_output("result").value, ensure_ascii=False)


def region_fill(ts) -> str:
    """Fill color of region "a" in the map the session's `result` output shows."""
    return ts.get_output("result").value["payload"]["aes"]["a"]["base"]["fill_color"]


# --- the page key -------------------------------------------------------------

# One case per setting output_map() records; each differs from "base" in that setting
# only. Sets inside the settings exercise PYTHONHASHSEED-dependent order.
KEY_CASES = """
from shinymap import Legend, Outline, Wash, aes, output_map
from shinymap.mode import Display
from shinymap.uicore import _registry

O = Outline.from_dict({"a": "M 0 0 L 4 0 L 4 4 Z", "b": "M 5 0 L 9 0 L 9 4 Z",
                       "_metadata": {"viewBox": "0 0 10 5", "tags": {"x", "y", "z", "w"}}})
O2 = Outline.from_dict({"a": "M 0 0 L 4 0 L 4 5 Z", "b": "M 5 0 L 9 0 L 9 4 Z",
                        "_metadata": {"viewBox": "0 0 10 5", "tags": {"x", "y", "z", "w"}}})
WC = Wash(shape=aes.ByState(base=aes.Shape(fill_color="lavender")))
WC2 = Wash(shape=aes.ByState(base=aes.Shape(fill_color="honeydew")))
IX = aes.Indexed
CASES = {
    "base": lambda: output_map("r", O),
    "id": lambda: output_map("r2", O),
    "outline": lambda: output_map("r", O2),
    "tooltips": lambda: output_map("r", O, tooltips={"a": "A"}),
    "tooltips text": lambda: output_map("r", O, tooltips={"a": "A!"}),
    "view_box": lambda: output_map("r", O, view_box=(0, 0, 10, 6)),
    "clickable": lambda: output_map("r", O, mode=Display(clickable=True)),
    "input_id": lambda: output_map("r", O, mode=Display(clickable=True, input_id="c")),
    "mode aes": lambda: output_map("r", O, mode=Display(aes=IX(fill_color=["white", "red"]))),
    "mode aes 2": lambda: output_map("r", O, mode=Display(aes=IX(fill_color=["white", "blue"]))),
    "aes": lambda: output_map("r", O, aes=aes.ByGroup(a=aes.Shape(fill_color="plum"))),
    "aes order": lambda: output_map(
        "r", O, aes=aes.ByGroup(a=aes.Shape(fill_color="plum"), b=aes.Shape(fill_color="gold"))
    ),
    "aes order 2": lambda: output_map(
        "r", O, aes=aes.ByGroup(b=aes.Shape(fill_color="gold"), a=aes.Shape(fill_color="plum"))
    ),
    "hover None": lambda: output_map("r", O, aes=aes.ByGroup(__all=aes.ByState(hover=None))),
    "hover unset": lambda: output_map("r", O, aes=aes.ByGroup(__all=aes.ByState())),
    "layers": lambda: output_map("r", O, layers={"overlay": ["b"]}),
    "wash": lambda: WC.output_map("r", O),
    "wash color": lambda: WC2.output_map("r", O),
    "legend": lambda: output_map("r", O, legend=Legend(title="A")),
    "legend title": lambda: output_map("r", O, legend=Legend(title="B")),
    "legend labels": lambda: output_map("r", O, legend=Legend(title="A", labels={6: "1M"})),
}

def keys():
    out = {}
    for name, make in CASES.items():
        make()
        rid = "r2" if name == "id" else "r"
        out[name] = next(reversed(_registry._page[rid]))
        _registry._page.clear()
    return out
"""


def _keys_in_process(hash_seed: str) -> dict[str, str]:
    code = KEY_CASES + "\nimport json; print(json.dumps(keys()))"
    env = {**os.environ, "PYTHONHASHSEED": hash_seed}
    out = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True
    )
    return json.loads(out.stdout)


class TestPageKey:
    def test_same_settings_same_key_in_other_processes(self):
        """Static UI's GET and websocket may reach different workers."""
        first = _keys_in_process("0")
        assert _keys_in_process("12345") == first

    def test_each_setting_changes_the_key(self):
        keys = _keys_in_process("0")
        assert len(set(keys.values())) == len(keys)

    def test_key_ignores_set_order(self):
        assert settings_key("r", {"b": {1, 2, 3}}) == settings_key("r", {"b": {3, 2, 1}})

    def test_key_sorts_sets_of_mixed_types(self):
        assert settings_key("r", {"b": {1, "a", None}}) == settings_key("r", {"b": {None, "a", 1}})

    def test_dict_order_changes_the_key(self):
        assert settings_key("r", {"a": 1, "b": 2}) != settings_key("r", {"b": 2, "a": 1})

    def test_group_order_changes_the_key(self):
        """ByGroup order decides which group wins where groups overlap."""
        red, blue = aes.Shape(fill_color="red"), aes.Shape(fill_color="blue")
        first = settings_key("r", {"aes": aes.ByGroup(g1=red, g2=blue)})
        assert first != settings_key("r", {"aes": aes.ByGroup(g2=blue, g1=red)})

    def test_key_keeps_types_apart(self):
        assert settings_key("r", {"a": 1}) != settings_key("r", {"a": True})
        assert settings_key("r", {"a": None}) != settings_key("r", {"a": 0})

    def test_every_field_reaches_the_key(self):
        """A field the key skipped would let two settings share a key."""
        state = aes.ByState(base=aes.Shape(fill_color="red"), hover=None)
        written = _registry._json(state)
        for slot in ("base", "select", "hover"):
            assert f'"{slot}"' in written
        assert '"_groups"' in _registry._json(aes.ByGroup(a=state))

    def test_unknown_values_raise(self):
        with pytest.raises(TypeError, match="callable"):
            settings_key("r", {"tooltips": {"a": lambda: "x"}})
        with pytest.raises(TypeError, match="object"):
            settings_key("r", {"tooltips": {"a": object()}})

    def test_value_types_reach_the_key(self):
        """NumPy numbers and dates (in a viewBox or metadata) key by their value."""
        import datetime

        np = pytest.importorskip("numpy")
        a = settings_key("r", {"view_box": (np.int64(0), datetime.date(2026, 1, 1))})
        b = settings_key("r", {"view_box": (np.int64(0), datetime.date(2026, 1, 1))})
        c = settings_key("r", {"view_box": (np.int64(1), datetime.date(2026, 1, 1))})
        assert a == b != c
        with pytest.raises(TypeError, match="ndarray; give a tuple or list"):
            settings_key("r", {"view_box": np.array([0, 0, 100, 50])})

    def test_page_scope_entry_is_embedded_as_key(self):
        tags = str(output_map("_reg_embed", OUTLINE))
        key = next(reversed(_registry._page["_reg_embed"]))
        assert f'data-shinymap-key="{key}"' in tags
        assert f'data-shinymap-key-input="{key_input_id("_reg_embed")}"' in tags
        _registry._page.pop("_reg_embed")

    def test_page_entries_are_capped_per_id(self, monkeypatch):
        monkeypatch.setattr(_registry, "PAGE_ENTRIES_PER_ID", 3)
        for color in ["red", "green", "blue", "gold"]:
            output_map("_reg_cap", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color=color)))
        output_map("_reg_other", OUTLINE)
        assert len(_registry._page["_reg_cap"]) == 3
        assert len(_registry._page["_reg_other"]) == 1
        _registry._page.pop("_reg_cap")
        _registry._page.pop("_reg_other")

    def test_without_session_latest_entry_is_read(self):
        output_map("_reg_latest", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color="red")))
        output_map("_reg_latest", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color="blue")))
        pic = StillLife(Map(), map_id="_reg_latest")
        assert pic.aes("a")["fill_color"] == "blue"
        _registry._page.pop("_reg_latest")


# --- sessions -----------------------------------------------------------------


class TestSessionScope:
    @in_own_thread
    def test_dynamic_output_map_stays_with_its_session(self):
        """output_map() from @render.ui: B's settings never reach A's map."""
        app = APPS / "registry_dynamic.py"
        with TestServerSession(app) as a:
            a.set_inputs(color="plum", again=0)
            assert region_fill(a) == "plum"
            with TestServerSession(app) as b:
                b.set_inputs(color="tomato", again=0)
                assert region_fill(b) == "tomato"
                a.set_inputs(again=1)
                assert region_fill(a) == "plum"
                assert a.get_output("still") == "plum"
                assert b.get_output("still") == "tomato"

    @in_own_thread
    def test_rebuilt_output_map_redraws(self):
        app = APPS / "registry_dynamic.py"
        with TestServerSession(app) as a:
            a.set_inputs(color="plum", again=0)
            assert region_fill(a) == "plum"
            a.set_inputs(color="gold")
            assert region_fill(a) == "gold"

    @in_own_thread
    def test_express_hold_stays_with_its_session(self):
        """Row H of #177: each session run's settings stay with that session."""
        app = APPS / "registry_express_hold.py"
        with TestServerSession(app) as a:
            a.set_inputs(again=0)
            first = region_fill(a)
            assert first == a.get_output("run_color")
            with TestServerSession(app) as b:
                b.set_inputs(again=0)
                assert region_fill(b) == b.get_output("run_color") != first
                a.set_inputs(again=1)
                assert region_fill(a) == first

    @in_own_thread
    def test_legend_stays_with_its_session(self):
        """output_map(legend=) in @render.ui, and StillLife(map_id=) drawing it."""
        app = APPS / "registry_legend.py"
        with TestServerSession(app) as a:
            a.set_inputs(title="Alpha", again=0)
            with TestServerSession(app) as b:
                b.set_inputs(title="Bravo", again=0)
                a.set_inputs(again=1)
                assert "Alpha" in map_json(a) and "Bravo" not in map_json(a)
                assert "Bravo" in map_json(b)
                still_a, still_b = a.get_output("still").value, b.get_output("still").value
                assert "Alpha" in still_a and "Bravo" not in still_a
                assert "Bravo" in still_b

    @in_own_thread
    def test_express_legend_stays_with_its_session(self):
        app = APPS / "registry_express_legend.py"
        with TestServerSession(app) as a:
            a.set_inputs(again=0)
            mine = a.get_output("run_title").value
            with TestServerSession(app) as b:
                b.set_inputs(again=0)
                other = b.get_output("run_title").value
                assert other != mine and other in map_json(b)
                a.set_inputs(again=1)
                assert mine in map_json(a) and other not in map_json(a)

    @in_own_thread
    def test_session_entries_are_freed_when_session_ends(self):
        app = APPS / "registry_dynamic.py"
        before = set(_registry._session)
        with TestServerSession(app) as a:
            a.set_inputs(color="plum", again=0)
            assert len(set(_registry._session) - before) == 1
        assert set(_registry._session) == before


class TestPageScopeInSession:
    APP = APPS / "registry_static.py"

    def _key(self) -> str:
        import importlib.util

        spec = importlib.util.spec_from_file_location("_reg_static_app", self.APP)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return re.search(r'data-shinymap-key="([0-9a-f]+)"', str(module.app_ui)).group(1)

    @in_own_thread
    def test_waits_silently_for_the_key(self):
        with TestServerSession(self.APP) as a:
            assert a.get_output("result").status == "silent"

    @in_own_thread
    def test_draws_with_the_page_entry_named_by_the_key(self):
        key = self._key()
        with TestServerSession(self.APP) as a:
            a.set_inputs(**{key_input_id("result"): key})
            assert region_fill(a) == "plum"

    @in_own_thread
    def test_unknown_key_asks_for_a_reload(self):
        with TestServerSession(self.APP) as a:
            a.set_inputs(**{key_input_id("result"): "0" * 64})
            assert "Reload the page" in a.get_output("result").error

    @in_own_thread
    def test_key_input_is_excluded_from_bookmarks(self):
        key = self._key()
        with TestServerSession(self.APP) as a:
            a.set_inputs(**{key_input_id("result"): key})
            region_fill(a)
            assert key_input_id("result") in a._async_session._session.bookmark.exclude


def test_wash_output_map_records_its_wash():
    wc = Wash(shape=aes.ByState(base=aes.Shape(fill_color="lavender")))
    wc.output_map("_reg_wash", OUTLINE, mode=Display())
    assert _registry._pop_page_settings("_reg_wash")["wash_config"] is wc.config
