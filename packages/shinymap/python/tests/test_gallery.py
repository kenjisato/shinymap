"""Integration tests for the gallery apps (examples/gallery/<name>/app.py)."""

import runpy
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from shinymap.outline import load_sample

GALLERY = Path(__file__).parent.parent / "examples" / "gallery"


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


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/flowchart/app.py"], indirect=True)
def test_flowchart_steps_stay_in_range(shiny_app: Page):
    step = shiny_app.locator("#step")
    expect(step).to_have_text("Step 1 of 5: Collect")
    shiny_app.locator("#back").click()
    expect(step).to_have_text("Step 1 of 5: Collect")
    for _ in range(6):
        shiny_app.locator("#next").click()
        shiny_app.wait_for_timeout(100)
    expect(step).to_have_text("Step 5 of 5: Report")
    expect(shiny_app.locator(".shiny-output-error")).to_have_count(0)


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/flowchart/app.py"], indirect=True)
def test_flowchart_click_shows_description(shiny_app: Page):
    about = shiny_app.locator("#about")
    expect(about).to_contain_text("Click a step")
    click_paths(shiny_app, [2])  # the third box, "Explore"
    expect(about).to_contain_text("Explore")


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/park-finder/app.py"], indirect=True)
def test_park_finder_filters_by_state(shiny_app: Page):
    # Each sample-map region is one path, drawn in outline order
    order = list(load_sample("us_states").main_regions())
    rows = shiny_app.locator("#parks tbody tr")
    expect(rows).to_have_count(25)  # every park before any click
    click_paths(shiny_app, [order.index("WY")])
    expect(rows).to_have_count(2)  # Grand Teton, Yellowstone
    expect(shiny_app.locator("#parks tbody")).to_contain_text("Yellowstone")
    click_paths(shiny_app, [order.index("MT")])
    expect(rows).to_have_count(3)  # Glacier joins; Yellowstone is listed once
    expect(rows.filter(has_text="Yellowstone")).to_have_count(1)


def test_prefecture_population_colors_every_prefecture():
    g = runpy.run_path(str(GALLERY / "prefecture-population" / "app.py"))
    prefectures = set(load_sample("japan").main_regions())
    assert len(prefectures) == 47
    assert set(g["POPULATION"]) == prefectures  # no gray "no data" region
    assert set(g["colors"]) == prefectures


@pytest.mark.integration
@pytest.mark.parametrize("shiny_app", ["gallery/prefecture-population/app.py"], indirect=True)
def test_prefecture_population_click_shows_value(shiny_app: Page):
    about = shiny_app.locator("#about")
    expect(about).to_contain_text("Click a prefecture")
    # Find Tokyo by its path data: JS puts integer-like keys ("10"-"47") before
    # "01"-"09", so drawing order is not outline order on this map. Its islands
    # put the box's center at sea, so dispatch the click instead of aiming it.
    d = str(load_sample("japan").main_regions()["13"][0].d)
    shiny_app.locator(f'svg[role="img"] path[d^="{d[:40]}"]').dispatch_event("click")
    expect(about).to_contain_text("Tokyo (東京都): 14,048,000")


@pytest.mark.integration
@pytest.mark.parametrize(
    "shiny_app",
    [
        "gallery/seat-picker/app.py",
        "gallery/color-wheel/app.py",
        "gallery/floor-plan/app.py",
        "gallery/flowchart/app.py",
        "gallery/park-finder/app.py",
        "gallery/prefecture-population/app.py",
    ],
    indirect=True,
)
def test_gallery_app_has_no_browser_errors(shiny_app: Page):
    errors: list[str] = []
    shiny_app.on(
        "console",
        lambda msg: errors.append(msg.text)
        if msg.type == "error" and "favicon" not in msg.location.get("url", "")
        else None,
    )
    shiny_app.reload()
    shiny_app.wait_for_selector("svg[role='img']")
    shiny_app.wait_for_timeout(1000)
    assert errors == []
