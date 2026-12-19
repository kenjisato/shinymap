"""Switching the map from the server: @render_map returns Map(outline) (#254).

output_map() stays in the UI, with no outline or with another one.
"""

import json

import pytest
from playwright.sync_api import Browser, Page
from shiny.pytest import create_app_fixture

pytestmark = pytest.mark.integration

app_bare = create_app_fixture("../examples/app_switch_outline.py")
app_override = create_app_fixture("apps/switch_outline_override.py")


def payload(page: Page) -> dict:
    raw = page.get_attribute("#result [data-shinymap-payload]", "data-shinymap-payload")
    return json.loads(raw)


def choose(page: Page, which: str, first_id: str) -> None:
    page.check(f"input[value={which}]")
    page.wait_for_function(
        f"JSON.parse(document.querySelector('#result [data-shinymap-payload]')"
        f".dataset.shinymapPayload).region_order.includes('{first_id}')"
    )


def tooltips(page: Page) -> list[str]:
    return page.locator("#result svg path title").all_text_contents()


def click_reports(page: Page, nth: int = 10) -> str:
    page.wait_for_function("document.querySelector('#clicked').innerText === 'Click a region'")
    page.locator("#result svg path").nth(nth).click()
    page.wait_for_function("document.querySelector('#clicked').innerText.startsWith('Clicked: ')")
    return page.inner_text("#clicked").removeprefix("Clicked: ")


@pytest.mark.parametrize("app_name", ["app_bare", "app_override"])
def test_map_follows_the_choice(page: Page, app_name: str, request: pytest.FixtureRequest):
    app = request.getfixturevalue(app_name)
    page.goto(app.url)
    page.wait_for_selector("#result svg path")
    svg = "#result svg"
    japan = payload(page)
    assert "13" in japan["region_order"] and "CA" not in japan["region_order"]
    assert page.get_attribute(svg, "viewBox") == "0.0 0.0 801.0 1012.22"
    assert "Kagoshima" in tooltips(page) and "Alaska" not in tooltips(page)
    assert click_reports(page) in japan["tooltips"].values()

    choose(page, "us_states", "AK")
    us = payload(page)
    assert len(us["region_order"]) == 52 and "13" not in us["region_order"]
    assert page.get_attribute(svg, "viewBox") == "0.0 0.0 800.0 573.24"
    assert "Alaska" in tooltips(page) and "Kagoshima" not in tooltips(page)
    assert click_reports(page) in us["tooltips"].values()
    assert "steelblue" in json.dumps(us) and "tomato" not in json.dumps(us)

    choose(page, "japan", "13")
    assert payload(page)["region_order"] == japan["region_order"]


def test_sessions_keep_their_own_map(browser: Browser, app_bare):
    a = browser.new_context().new_page()
    b = browser.new_context().new_page()
    a.goto(app_bare.url)
    b.goto(app_bare.url)
    a.wait_for_selector("#result svg path")
    b.wait_for_selector("#result svg path")
    choose(b, "us_states", "AK")
    a.reload()
    a.wait_for_selector("#result svg path")
    assert "13" in payload(a)["region_order"]
    choose(a, "us_states", "AK")
    choose(a, "japan", "13")
    b.wait_for_timeout(500)
    assert "AK" in payload(b)["region_order"]
    assert "13" in payload(a)["region_order"]
