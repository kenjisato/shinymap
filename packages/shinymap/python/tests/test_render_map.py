"""Tests for render_map decorator edge cases."""

import pytest
from shiny.pytest import create_app_fixture

from shinymap import output_map
from shinymap.outline import Outline
from shinymap.uicore._registry import _pop_page_settings

# Create fixture for the bug reproduction app
app_render_map_bug = create_app_fixture("apps/app_render_map_bug.py")


class TestRenderMapModeDefault:
    """Tests for render_map mode defaulting behavior."""

    @pytest.mark.integration
    def test_render_map_handles_missing_mode(self, page, app_render_map_bug):
        """Test that render_map handles missing mode in static_params.

        This tests the actual code path in _render_map.py that fails when
        mode is not in static_params.

        The bug: when output_map() is called without outline, mode is not
        stored in static_params. Then render_map tries to call mode.to_dict()
        on None, causing AttributeError.
        """
        # Navigate to the app (app_render_map_bug is a ShinyAppProc with .url property)
        page.goto(app_render_map_bug.url)

        # If the bug exists, the app would have crashed during render
        # Wait for the SVG to be visible (proves rendering succeeded)
        page.wait_for_selector("svg[role='img']", timeout=5000)

        # Verify the map rendered
        svg = page.locator("svg[role='img']")
        assert svg.is_visible()

    def test_output_map_without_outline_does_not_raise(self):
        """Test that output_map can be called without outline parameter."""
        result = output_map("test_map")
        assert result is not None

    @pytest.mark.unit
    def test_output_map_without_outline_registers_mode(self):
        """output_map(id, mode=...) without outline keeps the mode and click input (#44)."""
        from shinymap.mode import Display

        test_id = "_test_no_outline_mode"
        output_map(test_id, mode=Display(clickable=True))
        params = _pop_page_settings(test_id)

        assert params["mode"].clickable is True
        assert params["click_input_id"] == f"{test_id}_click"

    @pytest.mark.unit
    def test_render_without_outline_in_output_map_is_clickable(self):
        from shinymap import Map
        from shinymap.mode import Display
        from shinymap.uicore._render_map import _build_payload

        outline = Outline.from_dict({"a": "M0 0 L10 0 L10 10 Z"})
        test_id = "_test_no_outline_payload"
        output_map(test_id, mode=Display(clickable=True))
        static = _pop_page_settings(test_id)
        payload = _build_payload(Map(outline), static)

        assert "regions" in payload
        assert static["mode"].to_dict()["clickable"] is True


class TestMapAesForms:
    """Map(aes=...) accepts ByGroup, ByState and single aesthetics (regression in 0.3.0-dev)."""

    OUTLINE_DICT = {"a": "M0 0 L10 0 L10 10 Z", "b": "M20 0 L30 0 L30 10 Z"}

    def _payload(self, map_aes, with_output_map: bool):
        from shinymap import Map
        from shinymap.outline import Outline
        from shinymap.uicore._render_map import _build_payload

        outline = Outline.from_dict(self.OUTLINE_DICT)
        static: dict = {}
        if with_output_map:
            test_id = "_test_map_aes_forms"
            output_map(test_id, outline)
            static = _pop_page_settings(test_id)
        return _build_payload(Map(outline, aes=map_aes), static)

    @pytest.mark.unit
    @pytest.mark.parametrize("with_output_map", [False, True])
    @pytest.mark.parametrize("form", ["bystate", "shape"])
    def test_non_bygroup_aes_applies_to_all_regions(self, form, with_output_map):
        from shinymap import aes

        shape = aes.Shape(fill_color="#ff0000")
        map_aes = aes.ByState(base=shape) if form == "bystate" else shape

        payload = self._payload(map_aes, with_output_map)

        assert payload["aes"]["__all"]["base"]["fill_color"] == "#ff0000"
        # JS looks up __shape before __all, so the type default must carry it too
        assert payload["aes"]["__shape"]["base"]["fill_color"] == "#ff0000"
        # Wash select/hover defaults are kept
        assert payload["aes"]["__shape"]["select"] is not None

    @pytest.mark.unit
    def test_map_aes_keeps_output_map_region_entries(self):
        from shinymap import Map, aes
        from shinymap.outline import Outline
        from shinymap.uicore._render_map import _build_payload

        outline = Outline.from_dict(self.OUTLINE_DICT)
        test_id = "_test_map_aes_keeps_regions"
        output_map(test_id, outline, aes=aes.ByGroup(a=aes.Shape(fill_color="#123456")))
        static = _pop_page_settings(test_id)

        payload = _build_payload(Map(aes=aes.Shape(fill_color="#abcdef")), static)

        assert payload["aes"]["a"]["base"]["fill_color"] == "#123456"
        assert payload["aes"]["__shape"]["base"]["fill_color"] == "#abcdef"

    @pytest.mark.unit
    @pytest.mark.parametrize("with_output_map", [False, True])
    def test_bygroup_aes_keys_reach_payload(self, with_output_map):
        from shinymap import aes

        payload = self._payload(aes.ByGroup(a=aes.Shape(fill_color="#ff0000")), with_output_map)

        assert payload["aes"]["a"]["base"]["fill_color"] == "#ff0000"

    @pytest.mark.unit
    def test_dict_aes_is_rejected(self):
        with pytest.raises(TypeError, match="no longer accepts a dict"):
            self._payload({"a": {"fill_color": "#ff0000"}}, with_output_map=False)


class TestWashApplyAllOverridesTypeDefault:
    """aes=ByState/Shape on input_map/output_map must beat the wash's type default."""

    @pytest.mark.unit
    def test_shape_aes_reaches_shape_type_entry(self):
        from shinymap import aes, default_wash
        from shinymap.outline import Outline

        outline = Outline.from_dict({"a": "M0 0 L10 0 L10 10 Z"})
        resolved = default_wash.config.apply(aes.Shape(fill_color="#ff0000"), outline)

        assert resolved["__shape"].base.fill_color == "#ff0000"
        assert resolved["__all"].base.fill_color == "#ff0000"

    @pytest.mark.unit
    def test_line_aes_does_not_touch_shape_entry(self):
        from shinymap import aes, default_wash
        from shinymap.outline import Outline

        outline = Outline.from_dict({"a": "M0 0 L10 0 L10 10 Z"})
        default_fill = default_wash.config.apply(None, outline)["__shape"].base.fill_color
        resolved = default_wash.config.apply(aes.Line(stroke_color="#ff0000"), outline)

        assert resolved["__shape"].base.fill_color == default_fill
        assert resolved["__line"].base.stroke_color == "#ff0000"


class TestMapAesLayering:
    """Map(aes=...) is layered over output_map(aes=...) and resolved through one wash."""

    OUTLINE_DICT = {"a": "M0 0 L10 0 L10 10 Z", "b": "M20 0 L30 0 L30 10 Z"}

    def _payload(self, output_map_fn, map_aes, outline_in_output_map: bool = True):
        from shinymap import Map
        from shinymap.outline import Outline
        from shinymap.uicore._render_map import _build_payload

        outline = Outline.from_dict(self.OUTLINE_DICT)
        test_id = "_test_map_aes_layering"
        if outline_in_output_map:
            output_map_fn(test_id, outline)
            builder = Map(aes=map_aes)
        else:
            output_map_fn(test_id)
            builder = Map(outline, aes=map_aes)
        static = _pop_page_settings(test_id)
        return _build_payload(builder, static)["aes"]

    @pytest.mark.unit
    def test_bygroup_all_reaches_type_entry(self):
        from shinymap import aes

        payload = self._payload(output_map, aes.ByGroup(__all=aes.Shape(fill_color="#ff0000")))

        assert payload["__shape"]["base"]["fill_color"] == "#ff0000"

    @pytest.mark.unit
    def test_output_map_fields_survive_map_aes(self):
        from functools import partial

        from shinymap import aes

        om = partial(output_map, aes=aes.Shape(stroke_width=3))
        payload = self._payload(om, aes.Shape(fill_color="#ff0000"))

        assert payload["__shape"]["base"]["fill_color"] == "#ff0000"
        assert payload["__shape"]["base"]["stroke_width"] == 3

    @pytest.mark.unit
    def test_output_map_hover_none_survives_map_aes(self):
        from functools import partial

        from shinymap import aes

        om = partial(output_map, aes=aes.ByState(hover=None))
        payload = self._payload(om, aes.Shape(fill_color="#ff0000"))

        assert payload["__shape"]["hover"] is None

    @pytest.mark.unit
    @pytest.mark.parametrize("outline_in_output_map", [True, False])
    def test_custom_wash_is_used(self, outline_in_output_map):
        from shinymap import Wash, aes

        wc = Wash(shape=aes.Shape(fill_color="#111111"))
        payload = self._payload(
            wc.output_map, aes.Shape(stroke_width=2), outline_in_output_map=outline_in_output_map
        )

        assert payload["__shape"]["base"]["fill_color"] == "#111111"
        assert payload["__shape"]["base"]["stroke_width"] == 2

    @pytest.mark.unit
    def test_select_only_bystate_keeps_base_default(self):
        from shinymap import aes, default_wash

        payload = self._payload(output_map, aes.ByState(select=aes.Shape(fill_color="#ff0000")))
        default_fill = default_wash.config.shape.base.fill_color

        assert payload["__shape"]["select"]["fill_color"] == "#ff0000"
        assert payload["__shape"]["base"]["fill_color"] == default_fill


class TestElementKind:
    @pytest.mark.unit
    def test_kinds(self):
        from shinymap import aes
        from shinymap.uicore._wash import element_kind

        assert element_kind(aes.Shape()) == "shape"
        assert element_kind(aes.Line()) == "line"
        assert element_kind(aes.Text()) == "text"
        assert element_kind(aes.Path()) == "shape"
        assert element_kind(aes.Path(kind="line")) == "line"
        assert element_kind(aes.ByState(hover=aes.Line())) == "line"

    @pytest.mark.unit
    def test_text_aes_reaches_text_entry(self):
        from shinymap import aes, default_wash
        from shinymap.outline import Outline

        outline = Outline.from_dict({"a": "M0 0 L10 0 L10 10 Z"})
        resolved = default_wash.config.apply(aes.Text(fill_color="#ff0000"), outline)

        assert resolved["__text"].base.fill_color == "#ff0000"


app_click_with_render_ui = create_app_fixture("apps/app_click_with_render_ui.py")


class TestInitialValueRace:
    @pytest.mark.integration
    def test_click_right_after_load_is_kept(self, page, app_click_with_render_ui):
        """A pending initial-value retry must not overwrite the user's first click.

        The bridge retries setInputValue(id, initial) every 50 ms until Shiny is
        ready. To open that window deterministically, hide Shiny.setInputValue
        from the bridge until the test says so, then click right away.
        """
        page.add_init_script(
            """
            let real;
            Object.defineProperty(window, "Shiny", {
              configurable: true,
              get() { return real; },
              set(v) {
                real = new Proxy(v, {
                  get(t, k) {
                    if (k === "setInputValue" && !window.__shinyReady) return undefined;
                    return Reflect.get(t, k);
                  },
                });
              },
            });
            """
        )
        page.goto(app_click_with_render_ui.url)
        page.wait_for_selector("#pick svg path", state="attached", timeout=10000)
        page.evaluate(
            "() => { window.__shinyReady = true;"
            " document.querySelectorAll('#pick svg > g')[1].querySelectorAll('path')[1]"
            ".dispatchEvent(new MouseEvent('click', {bubbles: true})); }"
        )
        page.wait_for_timeout(1500)
        assert page.locator("#picked").inner_text() == "picked: b"


app_region_states = create_app_fixture("apps/app_region_states.py")


class TestRegionStateLooks:
    """Selection and hover overlays use the region's own ByState, not only __all."""

    @staticmethod
    def _layer(page, map_id, index):
        return page.evaluate(
            f"() => [...document.querySelectorAll('#{map_id} svg > g')[{index}]"
            ".querySelectorAll('path')].map(p => [p.getAttribute('fill'),"
            " p.getAttribute('stroke'), p.getAttribute('stroke-width')])"
        )

    @pytest.mark.integration
    @pytest.mark.parametrize("map_id", ["i", "o"])
    def test_region_select_and_hover(self, page, app_region_states, map_id):
        page.set_viewport_size({"width": 1000, "height": 800})
        page.goto(app_region_states.url)
        page.wait_for_selector(f"#{map_id} svg path", state="attached", timeout=10000)
        page.wait_for_timeout(1000)

        # Selection overlay (layer 3) uses region a's select fill
        assert self._layer(page, map_id, 3)[0][0] == "#ff0000"

        base = page.locator(f"#{map_id} svg > g").nth(1).locator("path")
        for idx, expected in ((0, [["#ff0000", "#00aa00", "5"]]), (1, [])):
            box = base.nth(idx).bounding_box()
            page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.wait_for_timeout(300)
            # Hover overlay (layer 4): region a's hover; none for b (hover=None)
            assert self._layer(page, map_id, 4) == expected

    @pytest.mark.integration
    @pytest.mark.parametrize("map_id", ["i", "o"])
    def test_region_id_starting_with_underscore(self, page, app_region_states, map_id):
        """A region entry applies for an ID such as "_c" (JS used to skip "_" IDs)."""
        page.goto(app_region_states.url)
        page.wait_for_selector(f"#{map_id} svg path", state="attached", timeout=10000)
        page.wait_for_timeout(1000)
        fills = [p[0] for p in self._layer(page, map_id, 1)]
        assert "#ff8800" in fills


class TestDefaultWash:
    @pytest.mark.unit
    def test_default_wash_is_public_and_backs_top_level_functions(self):
        import shinymap
        from shinymap import default_wash
        from shinymap.types import WashResult

        assert isinstance(default_wash, WashResult)
        assert shinymap.input_map == default_wash.input_map
        assert shinymap.output_map == default_wash.output_map

    @pytest.mark.unit
    def test_default_wash_builds_for_stilllife(self):
        from shinymap import StillLife, default_wash

        outline = Outline.from_dict({"a": "M0 0 L10 0 L10 10 Z"})
        pic = StillLife(default_wash.build(outline, value={"a": 1}))
        assert pic.aes("a")["fill_color"] == default_wash.config.shape.select.fill_color


class TestMapFillColor:
    """Map(fill_color={region: color}) colors regions without building aes by hand."""

    OUTLINE_DICT = {"a": "M0 0 L10 0 L10 10 Z", "b": "M20 0 L30 0 L30 10 Z"}

    def _aes_payload(self, builder, with_output_map=False, **om_kwargs):
        from shinymap.uicore._render_map import _build_payload

        static: dict = {}
        if with_output_map:
            test_id = "_test_map_fill_color"
            output_map(test_id, Outline.from_dict(self.OUTLINE_DICT), **om_kwargs)
            static = _pop_page_settings(test_id)
        return _build_payload(builder, static)["aes"]

    @pytest.mark.unit
    def test_fill_color_per_region(self):
        from shinymap import Map

        outline = Outline.from_dict(self.OUTLINE_DICT)
        payload = self._aes_payload(Map(outline, fill_color={"a": "#ff0000"}))

        assert payload["a"]["base"]["fill_color"] == "#ff0000"
        assert "b" not in payload

    @pytest.mark.unit
    def test_fill_color_layers_over_aes_and_output_map(self):
        from shinymap import Map, aes

        builder = Map(
            aes=aes.ByGroup(a=aes.Shape(fill_color="#00ff00", stroke_width=3)),
            fill_color={"a": "#ff0000", "b": "#0000ff"},
        )
        payload = self._aes_payload(builder, with_output_map=True)

        assert payload["a"]["base"]["fill_color"] == "#ff0000"
        assert payload["a"]["base"]["stroke_width"] == 3  # kept from aes
        assert payload["b"]["base"]["fill_color"] == "#0000ff"

    @pytest.mark.unit
    def test_with_fill_color_chains(self):
        from shinymap import Map

        outline = Outline.from_dict(self.OUTLINE_DICT)
        builder = Map(outline).with_value({"a": 1}).with_fill_color({"b": "#123456"})
        assert self._aes_payload(builder)["b"]["base"]["fill_color"] == "#123456"


class TestRenderMapWashWithoutOutline:
    @pytest.mark.unit
    def test_wash_applies_when_map_has_no_aes(self):
        """wc.output_map(id) without outline + Map(outline) uses the wash (it was dropped)."""
        from shinymap import Map, Wash, aes
        from shinymap.uicore._render_map import _build_payload

        wc = Wash(shape=aes.Shape(fill_color="#123456"))
        wc.output_map("_test_wash_no_outline")
        static = _pop_page_settings("_test_wash_no_outline")
        outline = Outline.from_dict({"a": "M0 0 L10 0 L10 10 Z"})
        payload = _build_payload(Map(outline), static)
        assert payload["aes"]["__shape"]["base"]["fill_color"] == "#123456"


class TestRenderMapGeometry:
    """Regions, layers and viewBox @render_map sends (shared with StillLife)."""

    OUTLINE = Outline.from_dict(
        {
            "a": "M0 0 L10 0 L10 10 Z",
            "b": "M20 0 L30 0 L30 10 Z",
            "border": "M0 0 L30 0",
            "_metadata": {"overlay": ["border"]},
        }
    )

    def _payload(self, builder, **om_kwargs):
        from shinymap.uicore._render_map import _build_payload

        output_map("_test_geometry", **om_kwargs)
        return _build_payload(builder, _pop_page_settings("_test_geometry"))

    @pytest.mark.unit
    def test_map_outline_keeps_overlay_regions(self):
        from shinymap import Map

        payload = self._payload(Map(self.OUTLINE))
        assert "border" in payload["regions"]  # was dropped: only main regions were sent
        assert payload["layers"]["overlay"] == ["border"]

    @pytest.mark.unit
    def test_output_map_layers_apply_to_map_outline(self):
        from shinymap import Map

        payload = self._payload(Map(self.OUTLINE), outline=self.OUTLINE, layers={"hidden": ["b"]})
        assert payload["layers"]["hidden"] == ["b"]
        assert payload["layers"]["overlay"] == ["border"]

    @pytest.mark.unit
    def test_map_layers_merge_key_by_key(self):
        from shinymap import Map

        payload = self._payload(Map(self.OUTLINE, layers={"hidden": ["b"]}), outline=self.OUTLINE)
        assert payload["layers"]["hidden"] == ["b"]
        assert payload["layers"]["overlay"] == ["border"]  # kept, not replaced

    @pytest.mark.unit
    def test_map_outline_takes_precedence(self):
        from shinymap import Map

        other = Outline.from_dict({"z": "M0 0 L5 0 L5 5 Z"})
        payload = self._payload(Map(other), outline=self.OUTLINE)
        assert sorted(payload["regions"]) == ["z"]

    @pytest.mark.unit
    def test_output_map_view_box(self):
        from shinymap import Map

        payload = self._payload(Map(), outline=self.OUTLINE, view_box=(2, 3, 4, 5))
        assert payload["view_box"] == "2 3 4 5"


class TestRenderMapRenderer:
    """render_map is a Shiny Renderer (spec 008 FR-003)."""

    @pytest.mark.unit
    def test_call_forms_give_a_renderer(self):
        from shinymap import Map, Wash, render_map
        from shinymap.uicore._render_map import _MapRenderer

        def counts():
            return Map()

        assert isinstance(render_map(counts), _MapRenderer)
        assert isinstance(render_map()(counts), _MapRenderer)
        assert isinstance(Wash().render_map(counts), _MapRenderer)

    @pytest.mark.unit
    def test_auto_output_ui_is_output_map_of_its_wash(self):
        from shinymap import Map, render_map

        def _auto_ui_map():
            return Map()

        try:
            html = str(render_map(_auto_ui_map).auto_output_ui(height="480px"))
        finally:
            _pop_page_settings("_auto_ui_map")
        assert 'id="shinymap-container-_auto_ui_map"' in html
        assert "height:480px" in html.replace(" ", "")


def test_render_map_refuses_anything_but_a_map():
    """@render_map takes a Map only; other UI goes through @render.ui (#245)."""
    from htmltools import div

    from shinymap import render_map

    with pytest.raises(TypeError, match=r"must return a Map, got Tag.*@render\.ui"):
        # transform() raises before its first await: no event loop needed
        render_map().transform(div("not a map")).send(None)


class TestOutputMapIsATagList:
    """What output_map() returns keeps the list operations of a TagList."""

    @pytest.fixture
    def tags(self):
        yield output_map("_list_ops", Outline.from_dict({"a": "M0 0 L1 1"}))
        _pop_page_settings("_list_ops")

    def test_slice_gives_a_taglist(self, tags):
        from htmltools import TagList

        part = tags[:1]
        assert type(part) is TagList
        assert list(part) == list(tags)[:1]
        assert tags[0] is list(tags)[0]

    def test_repeat_gives_a_taglist(self, tags):
        from htmltools import TagList

        for twice in (tags * 2, 2 * tags):
            assert type(twice) is TagList
            assert len(twice) == 2 * len(tags)

    def test_copy_gives_a_taglist(self, tags):
        from htmltools import TagList

        copied = tags.copy()
        assert type(copied) is TagList
        assert str(copied) == str(TagList(*tags))
