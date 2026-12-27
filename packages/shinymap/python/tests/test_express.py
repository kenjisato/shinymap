"""Shiny Express support (spec 008): `with output_map(...)` and `@render_map`.

The guard tests pin the Express behavior the `with` form relies on: a render function
defined inside a `with` block reaches that block's context manager (research R1, R6).
"""

import sys
from collections.abc import Generator
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect
from shiny.express import wrap_express_app
from shiny.pytest import create_app_fixture

from shinymap.outline import load_sample

APPS = Path(__file__).parent / "apps"

TOKYO_D = str(load_sample("japan").main_regions()["13"][0].d)[:40]


def _tokyo(page: Page, root: str = "") -> str:
    return f'{root} svg[role="img"] path[d^="{TOKYO_D}"]'.strip()


@pytest.fixture
def apps_on_path() -> Generator[None, None, None]:
    sys.path.insert(0, str(APPS))
    yield
    sys.path.remove(str(APPS))


# Guard: the with block receives its render function ------------------------------


@pytest.mark.unit
def test_with_block_collects_its_render_function(apps_on_path):
    import _express_probe

    from shinymap.uicore._registry import _pop_page_settings
    from shinymap.uicore._render_map import _MapRenderer

    _express_probe.seen.clear()
    # The block raises "found no @render_map" unless the render function reaches it
    wrap_express_app(APPS / "express_guard_ok.py")

    (renderer,) = _express_probe.seen
    assert isinstance(renderer, _MapRenderer)
    settings = _pop_page_settings("result")
    assert settings["mode"].clickable is True
    assert list(settings["outline"].regions) == ["a"]


@pytest.mark.unit
def test_with_block_allows_code_that_displays_nothing(apps_on_path):
    import _express_probe

    from shinymap.uicore._registry import _pop_page_settings

    _express_probe.seen.clear()
    wrap_express_app(APPS / "express_guard_helpers.py")
    _pop_page_settings("result")

    (renderer,) = _express_probe.seen
    assert renderer.output_id == "result"


@pytest.mark.unit
def test_with_block_binds_the_output_map_for_stilllife(apps_on_path):
    import _express_probe

    from shinymap import Map, StillLife
    from shinymap.uicore._output_map import OutputMapTags

    _express_probe.seen.clear()
    wrap_express_app(APPS / "express_guard_as.py")

    (out,) = _express_probe.seen
    assert isinstance(out, OutputMapTags)
    assert StillLife(Map(value={"a": 1}), map=out).aes("a")["fill_color"] == "orange"


@pytest.mark.unit
@pytest.mark.parametrize(
    ("app", "message"),
    [
        ("express_guard_empty.py", "no @render_map"),
        ("express_guard_wrong_name.py", "other"),
        ("express_guard_extra.py", "found Tag"),
    ],
)
def test_with_block_rejects_anything_but_its_render_function(apps_on_path, app, message):
    with pytest.raises((TypeError, RuntimeError), match=message):
        wrap_express_app(APPS / app)


# Apps in a browser ---------------------------------------------------------------

express_with = create_app_fixture("apps/express_with.py")
express_bare = create_app_fixture("apps/express_bare.py")
express_module = create_app_fixture("apps/express_module.py")
express_leak_with = create_app_fixture("apps/express_leak_with.py", scope="function")
express_leak_bare = create_app_fixture("apps/express_leak_bare.py", scope="function")
express_leak_hold = create_app_fixture("apps/express_leak_hold.py", scope="function")


def _collect_errors(page: Page) -> list[str]:
    errors: list[str] = []
    page.on(
        "console",
        lambda msg: errors.append(msg.text)
        if msg.type == "error" and "favicon" not in msg.location.get("url", "")
        else None,
    )
    return errors


@pytest.mark.integration
def test_with_form_draws_one_output_that_responds(page: Page, express_with):
    errors = _collect_errors(page)
    page.goto(express_with.url)
    page.wait_for_selector("#result svg[role='img']")

    assert page.locator('[id="result"]').count() == 1
    box = page.locator("#shinymap-container-result").bounding_box()
    assert box is not None and round(box["height"]) == 320

    page.locator(_tokyo(page, "#pick")).dispatch_event("click")
    expect(page.locator(_tokyo(page, "#result"))).to_have_attribute("fill", "orange")

    page.locator(_tokyo(page, "#result")).dispatch_event("click")
    expect(page.locator("#clicked")).to_have_text("clicked: 13")
    assert errors == []


@pytest.mark.integration
def test_render_map_alone_draws(page: Page, express_bare):
    errors = _collect_errors(page)
    page.goto(express_bare.url)
    page.wait_for_selector("#result svg[role='img']")

    assert page.locator('[id="result"]').count() == 1
    box = page.locator("#shinymap-container-result").bounding_box()
    assert box is not None and round(box["height"]) == 320
    expect(page.locator(_tokyo(page, "#result"))).to_have_attribute("fill", "orange")
    assert errors == []


@pytest.mark.integration
def test_with_form_in_express_module(page: Page, express_module):
    errors = _collect_errors(page)
    page.goto(express_module.url)
    page.wait_for_selector("#b-result svg[role='img']")

    for ns, color in [("a", "orange"), ("b", "teal")]:
        page.locator(_tokyo(page, f"#{ns}-pick")).dispatch_event("click")
        expect(page.locator(_tokyo(page, f"#{ns}-result"))).to_have_attribute("fill", color)
        page.locator(_tokyo(page, f"#{ns}-result")).dispatch_event("click")
        expect(page.locator(f"#{ns}-clicked")).to_have_text("clicked: 13")
    assert errors == []


# Two sessions: settings must not leak from one to the other (spec 008 US2) ----------


def _two_sessions(page: Page, url: str) -> tuple[str | None, str | None, str | None]:
    """Tokyo's fill in session 1, in session 2, then in session 1 after a re-render."""
    page.goto(url)
    page.wait_for_selector("#result svg[role='img']")
    tokyo = page.locator(_tokyo(page, "#result"))
    first = tokyo.get_attribute("fill")

    other = page.context.new_page()
    other.goto(url)
    other.wait_for_selector("#result svg[role='img']")
    second = other.locator(_tokyo(other, "#result")).get_attribute("fill")

    page.locator("#go").click()
    page.wait_for_timeout(1000)
    again = tokyo.get_attribute("fill")
    other.close()
    return first, second, again


@pytest.mark.integration
def test_with_form_keeps_each_sessions_settings(page: Page, express_leak_with):
    first, second, again = _two_sessions(page, express_leak_with.url)
    assert first != second
    assert again == first


@pytest.mark.integration
def test_render_map_alone_uses_the_startup_settings_in_every_session(page: Page, express_leak_bare):
    first, second, again = _two_sessions(page, express_leak_bare.url)
    assert first == second == again


@pytest.mark.integration
def test_hold_form_keeps_each_sessions_settings(page: Page, express_leak_hold):
    """Since #71 (#243) the registry keeps each session's output_map settings."""
    first, second, again = _two_sessions(page, express_leak_hold.url)
    assert first != second
    assert again == first


express_example = create_app_fixture("../examples/app_express.py")


@pytest.mark.integration
def test_express_example_app(page: Page, express_example):
    """The app the Shiny Express vignette shows (examples/app_express.py)."""
    errors = _collect_errors(page)
    page.goto(express_example.url)
    page.wait_for_selector("#result svg[role='img']")
    page.locator(_tokyo(page, "#pick")).dispatch_event("click")
    expect(page.locator(_tokyo(page, "#result"))).to_have_attribute("fill", "orange")
    page.locator(_tokyo(page, "#result")).dispatch_event("click")
    expect(page.locator("#clicked")).to_have_text("You clicked Tokyo.")
    assert errors == []


express_stilllife = create_app_fixture("apps/express_stilllife.py")
core_stilllife = create_app_fixture("apps/app_stilllife_core.py")


@pytest.mark.integration
@pytest.mark.parametrize("app", ["express_stilllife", "core_stilllife"])
def test_stilllife_of_an_output_map(page: Page, app, request):
    """StillLife(..., map=out) uses that output_map's mode: the picked region is orange.

    Express: `with output_map(...) as out`; Core: `out = output_map(...)` in a static UI.
    """
    url = request.getfixturevalue(app).url
    page.goto(url)
    page.wait_for_selector("#result svg[role='img']")
    expect(page.locator("#svg_colors")).to_have_text("no orange")
    page.locator(_tokyo(page, "#pick")).dispatch_event("click")
    expect(page.locator(_tokyo(page, "#result"))).to_have_attribute("fill", "orange")
    expect(page.locator("#svg_colors")).to_have_text("orange in picture")
