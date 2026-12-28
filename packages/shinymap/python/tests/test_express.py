"""Shiny Express support (spec 008): `with output_map(...)` and `@render_map`.

The guard tests pin the Express behavior the `with` form relies on: a render function
defined inside a `with` block reaches that block's context manager (research R1, R6).
"""

import re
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

    with page.expect_download() as info:
        page.locator("#save").click()
    download = info.value
    assert download.suggested_filename == "picks.svg"
    svg = Path(download.path()).read_text()
    assert svg.startswith("<svg") and 'fill="orange"' in svg
    assert errors == []


# StillLife(result): the picture of the map its output shows (spec 008 US4) ------------

still_express = create_app_fixture("apps/still_express.py", scope="function")
still_core = create_app_fixture("apps/still_core.py", scope="function")


def _fill(page: Page, output: str, region: str) -> str | None:
    """Fill of region "a" or "b" (the apps' outline draws them in this order)."""
    paths = page.locator(f'#{output} svg[role="img"] path')
    expect(paths).to_have_count(2)
    return paths.nth("ab".index(region)).get_attribute("fill")


def _check_still_app(page: Page, url: str, color: str) -> tuple[str, str]:
    """Map and picture agree, in the root and in both modules; returns (a, b) fills."""
    page.goto(url)
    page.wait_for_selector("#m2-result svg[role='img']")
    page.fill("#color", color)
    page.locator("#color").blur()
    expect(page.locator("#still")).to_have_text(re.compile(f"^{color} "))
    a, b = _fill(page, "result", "a"), _fill(page, "result", "b")
    expect(page.locator("#still")).to_have_text(f"{a} {b}")
    assert a == color
    for ns in ("m1", "m2"):
        expect(page.locator(f"#{ns}-still")).to_have_text(_fill(page, f"{ns}-result", "b"))
    expect(page.locator("#outside")).to_have_text(_fill(page, "m1-result", "b"))
    assert page.locator("#outside").inner_text() == "navy"
    return a, b


@pytest.mark.integration
@pytest.mark.parametrize("app", ["still_express", "still_core"])
def test_stilllife_of_render_map_matches_the_map(page: Page, app, request):
    """Two sessions, each following its own input; two modules, one read from outside."""
    url = request.getfixturevalue(app).url
    errors = _collect_errors(page)
    _, b_first = _check_still_app(page, url, "orange")

    other = page.context.new_page()
    _, b_second = _check_still_app(other, url, "lime")
    if app == "still_express":
        assert b_first != b_second  # each run of the file has its own output_map color

    page.fill("#color", "pink")
    page.locator("#color").blur()
    expect(page.locator("#still")).to_have_text(f"pink {b_first}")
    assert _fill(page, "result", "a") == "pink"
    expect(other.locator("#still")).to_have_text(f"lime {b_second}")
    other.close()
    assert errors == []
