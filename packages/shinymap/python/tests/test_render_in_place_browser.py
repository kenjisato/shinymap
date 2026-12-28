"""@render_map redraws an output map in place (#245)."""

import pytest
from playwright.sync_api import Page, expect
from shiny.pytest import create_app_fixture

pytestmark = pytest.mark.integration

app = create_app_fixture("apps/render_in_place.py")

PATH_A = "#board svg path >> nth=0"  # region "a", the outline's first


def test_redraw_keeps_the_svg_nodes(page: Page, app):
    page.goto(app.url)
    a = page.locator(PATH_A)
    a.wait_for()
    # Mark the drawn nodes; a remount would replace them and lose the marks
    page.locator("#board svg").evaluate("e => { e.__kept = true }")
    a.evaluate("e => { e.__kept = true }")
    a.dispatch_event("click")
    expect(a).to_have_attribute("fill", "tomato")
    assert page.locator("#board svg").evaluate("e => e.__kept === true")
    assert a.evaluate("e => e.__kept === true")


def test_error_then_recovery(page: Page, app):
    page.goto(app.url)
    page.locator(PATH_A).wait_for()
    page.check("#fail")
    page.wait_for_selector("#board.shiny-output-error")
    assert "drawing failed" in page.inner_text("#board")
    page.uncheck("#fail")
    page.locator(PATH_A).wait_for()
    assert "shiny-output-error" not in (page.get_attribute("#board", "class") or "")
