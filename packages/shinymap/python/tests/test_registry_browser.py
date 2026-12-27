"""output_map()'s settings stay with their session or page, in a browser (#71).

Each test opens sessions on one server process, as Posit Connect or Posit Cloud does.
"""

import json

import pytest
from playwright.sync_api import Browser, Page
from shiny.pytest import create_app_fixture

pytestmark = pytest.mark.integration

app_request = create_app_fixture("apps/registry_request.py")
app_static = create_app_fixture("apps/registry_static.py")
app_module = create_app_fixture("apps/registry_module.py")
app_late = create_app_fixture("apps/registry_late.py")
app_switch = create_app_fixture("apps/registry_switch_ui.py")
app_bookmark = create_app_fixture("apps/registry_bookmark.py")


def fill(page: Page, output_id: str = "result") -> str:
    selector = f"#{output_id} svg path"
    page.wait_for_selector(selector)
    return page.eval_on_selector(selector, "e => e.getAttribute('fill')")


def region_ids(page: Page) -> list[str]:
    page.wait_for_selector("#result[data-shinymap-payload]")
    raw = page.get_attribute("#result", "data-shinymap-payload")
    return json.loads(raw)["region_order"]


def open_page(browser: Browser, url: str) -> Page:
    page = browser.new_context().new_page()
    page.goto(url)
    return page


def test_request_ui_stays_with_its_page(browser: Browser, app_request):
    """app_ui(request): each page keeps the settings it was served with."""
    a = open_page(browser, f"{app_request.url}?color=plum")
    assert fill(a) == "plum"
    b = open_page(browser, f"{app_request.url}?color=tomato")
    assert fill(b) == "tomato"
    a.click("#again")
    a.wait_for_timeout(1000)
    assert fill(a) == "plum"


def test_static_ui_key_arrives_with_init(page: Page, app_static):
    """The page key is part of Shiny's initial inputs: the first values carry the map."""
    sent: list[dict] = []
    received: list[dict] = []

    def on_ws(ws):
        ws.on("framesent", lambda f: sent.append(json.loads(f)) if f.startswith("{") else None)
        ws.on(
            "framereceived",
            lambda f: received.append(json.loads(f)) if f.startswith("{") else None,
        )

    page.on("websocket", on_ws)
    page.goto(app_static.url)
    assert fill(page) == "plum"
    init = next(m for m in sent if m.get("method") == "init")
    # Typed, so the server keeps it out of bookmarks as it arrives
    assert ".shinymap_key_result:shinymap.pageKey" in init["data"]
    first_values = next(m for m in received if m.get("values"))
    assert "result" in first_values["values"]


def test_module_page_keys_are_namespaced(page: Page, app_module):
    page.goto(app_module.url)
    assert fill(page, "m1-result") == "plum"
    assert fill(page, "m2-result") == "tomato"


def test_page_scope_tag_inserted_later_draws(page: Page, app_late):
    """A prebuilt output_map placed by @render.ui waits for its key, then draws."""
    page.goto(app_late.url)
    page.wait_for_timeout(500)
    page.click("#show")
    assert fill(page) == "plum"


def test_switching_outline_stays_with_its_session(browser: Browser, app_switch):
    """Two-step switch: sessions choosing different maps never draw each other's."""
    a = open_page(browser, app_switch.url)
    japan = region_ids(a)
    b = open_page(browser, app_switch.url)
    b.check("input[value=us_states]")
    b.wait_for_function("document.querySelectorAll('#result svg path').length > 0")
    b.wait_for_timeout(1000)
    us_states = region_ids(b)
    assert "01" in japan and "AK" in us_states
    assert "AK" not in japan and "01" not in us_states
    # A redraws (switch away and back); it must still show Japan
    a.check("input[value=us_states]")
    a.wait_for_timeout(1000)
    a.check("input[value=japan]")
    a.wait_for_timeout(1000)
    assert region_ids(a) == japan
    assert region_ids(b) == us_states


def payload_text(page: Page) -> str:
    return page.get_attribute("#result", "data-shinymap-payload")


def test_switching_outline_redraws_the_map(page: Page, app_switch):
    page.goto(app_switch.url)
    page.wait_for_selector("#result svg path")
    japan = region_ids(page)
    # The data follows the map: Tokyo's color is drawn, California's is trimmed away
    assert "tomato" in payload_text(page) and "steelblue" not in payload_text(page)
    page.check("input[value=us_states]")
    page.wait_for_timeout(1000)
    us_states = region_ids(page)
    assert us_states != japan
    assert len(us_states) == 52
    assert "steelblue" in payload_text(page) and "tomato" not in payload_text(page)
    page.check("input[value=japan]")
    page.wait_for_timeout(1000)
    assert region_ids(page) == japan


def test_page_key_stays_out_of_bookmarks(browser: Browser, app_bookmark):
    page = open_page(browser, app_bookmark.url)
    assert fill(page) == "plum"
    page.fill("#note", "restored")
    page.wait_for_timeout(500)
    page.click("[id='._bookmark_']")
    page.wait_for_function("location.search.includes('_inputs_')")
    assert "shinymap_key" not in page.url
    restored = open_page(browser, page.url)
    assert fill(restored) == "plum"
    assert restored.input_value("#note") == "restored"
