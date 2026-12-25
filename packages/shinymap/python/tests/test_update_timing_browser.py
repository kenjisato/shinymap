"""update_map() reaches the map in the order the server sent it (#155, review of #299)."""

import pytest
from playwright.sync_api import Page
from shiny.pytest import create_app_fixture

pytestmark = pytest.mark.integration

app = create_app_fixture("apps/update_timing.py")


def wait_text(page: Page, expected: str) -> None:
    page.wait_for_function(
        f"() => document.querySelector('#values')?.innerText === {expected!r}", timeout=6000
    )


def region(page: Page, map_id: str, title: str):
    return page.locator(f"#{map_id} svg path title", has_text=title).locator("..")


def wait_fill(page: Page, map_id: str, title: str, rgb: str) -> None:
    page.wait_for_function(
        "([m, t, rgb]) => [...document.querySelectorAll(`#${m} svg path`)].some("
        "p => p.querySelector('title')?.textContent === t && getComputedStyle(p).fill === rgb)",
        arg=[map_id, title, rgb],
        timeout=6000,
    )


def test_outline_reset_survives_a_second_update(page: Page, app) -> None:
    page.goto(app.url)
    wait_text(page, "m=()")
    for _ in range(8):  # the reset was lost in about half the runs
        region(page, "m", "A").click()
        wait_text(page, "m=('a',)")
        page.click("#both")
        wait_fill(page, "m", "C", "rgb(255, 99, 71)")
        wait_text(page, "m=()")
        page.click("#back")
        region(page, "m", "A").wait_for()


def test_rebuilt_map_takes_the_new_outline(page: Page, app) -> None:
    page.goto(app.url)
    region(page, "r", "A").wait_for()
    page.click("#rebuild")
    region(page, "r", "C").wait_for()
    assert region(page, "r", "A").count() == 0
    page.click("#paint_r")
    wait_fill(page, "r", "C", "rgb(255, 215, 0)")


def test_update_before_render_ui(page: Page, app) -> None:
    page.goto(app.url)
    wait_fill(page, "s", "A", "rgb(221, 160, 221)")
    wait_text(page, "m=()")  # the session is still up
