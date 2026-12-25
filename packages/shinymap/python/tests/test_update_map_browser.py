"""update_map repaints an input_map and keeps the user's selection (#155)."""

import pytest
from playwright.sync_api import Page
from shiny.pytest import create_app_fixture

pytestmark = pytest.mark.integration

app = create_app_fixture("../examples/app_update_map.py")

RED = "#hues svg path >> nth=0"


def wait_text(page: Page, expected: str) -> None:
    page.wait_for_function(
        f"() => document.querySelector('#picked')?.innerText === {expected!r}", timeout=6000
    )


def fill(page: Page) -> str:
    return page.locator(RED).evaluate("el => getComputedStyle(el).fill")


def test_tone_switch_repaints_and_keeps_the_pick(page: Page, app) -> None:
    page.goto(app.url)
    wait_text(page, "Picked: none")
    page.locator(RED).click()
    wait_text(page, "Picked: red")
    vivid = fill(page)

    page.check("input[value=light]")
    page.wait_for_function(
        f"() => getComputedStyle(document.querySelector('#hues svg path')).fill !== {vivid!r}",
        timeout=6000,
    )
    assert fill(page) == "rgb(255, 192, 203)"  # pink
    wait_text(page, "Picked: red")

    page.click("#clear")
    wait_text(page, "Picked: none")
    assert fill(page) == "rgb(255, 192, 203)"  # clearing keeps the tone
