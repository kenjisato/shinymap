"""Integration tests for the gallery apps (examples/gallery/<name>/app.py)."""

import pytest
from playwright.sync_api import Page, expect


def click_paths(page: Page, indices: list[int], svg: int = 0, tag: str = "path") -> None:
    """Click region paths by their drawing order (the DOM carries no region IDs)."""
    paths = page.locator("svg[role='img']").nth(svg).locator(tag)
    for i in indices:
        paths.nth(i).click()
        page.wait_for_timeout(200)


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/seat-picker/app.py"], indirect=True)
def test_seat_picker_caps_at_four(shiny_app: Page):
    click_paths(shiny_app, [0, 1, 2, 3, 4])  # A1 ... A5
    expect(shiny_app.locator("#chosen")).to_have_text("Selected: A1, A2, A3, A4")


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/color-wheel/app.py"], indirect=True)
def test_color_wheel_starts_empty_then_picks(shiny_app: Page):
    expect(shiny_app.locator("#chosen")).to_contain_text("none")
    click_paths(shiny_app, [0], tag="circle")  # the first circle, red
    expect(shiny_app.locator("#chosen")).to_contain_text("red")


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/floor-plan/app.py"], indirect=True)
def test_floor_plan_lists_all_rooms_and_cycles(shiny_app: Page):
    rows = shiny_app.locator("#status tbody tr")
    expect(rows).to_have_count(6)
    expect(shiny_app.locator("#status tbody")).not_to_contain_text("in use")
    first = rows.first  # the first room, "Lobby"
    expect(first).to_contain_text("free")
    for state in ["in use", "cleaning", "free"]:
        click_paths(shiny_app, [0])
        expect(first).to_contain_text(state)
