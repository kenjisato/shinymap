"""update_map(outline=) switches an input_map's regions in the browser (#155)."""

import pytest
from playwright.sync_api import Page
from shiny.pytest import create_app_fixture

pytestmark = pytest.mark.integration

app = create_app_fixture("apps/update_outline.py")


def wait_text(page: Page, expected: str) -> None:
    page.wait_for_function(
        f"() => document.querySelector('#values')?.innerText === {expected!r}", timeout=6000
    )


def shows_title(page: Page, title: str) -> None:
    page.wait_for_function(
        "t => [...document.querySelectorAll('#m svg path title')].some(e => e.textContent === t)",
        arg=title,
        timeout=6000,
    )


def titles(page: Page) -> list[str]:
    return sorted(set(page.locator("#m svg path title").all_text_contents()))


def test_switch_outline_then_paint(page: Page, app) -> None:
    page.goto(app.url)
    wait_text(page, "m=()")
    page.locator("#m svg path title", has_text="A").locator("..").click()
    wait_text(page, "m=('a',)")

    page.check("input[value=cde]")
    shows_title(page, "C")
    assert titles(page) == ["C", "D"]  # e is in the new outline's overlay: no tooltip
    wait_text(page, "m=()")  # the selection named the old regions

    page.locator("#m svg path title", has_text="D").locator("..").click()
    wait_text(page, "m=('d',)")

    page.click("#paint")
    page.wait_for_function(
        "() => [...document.querySelectorAll('#m svg path')].some("
        "p => p.querySelector('title')?.textContent === 'C' "
        "&& getComputedStyle(p).fill === 'rgb(255, 99, 71)')",
        timeout=6000,
    )
    wait_text(page, "m=('d',)")  # painting keeps the selection

    page.check("input[value=ab]")
    shows_title(page, "A")
    assert titles(page) == ["A", "B"]
