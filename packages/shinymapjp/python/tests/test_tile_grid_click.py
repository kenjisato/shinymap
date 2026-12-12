"""Clicking a cell's label selects the cell (spec 007, User Story 2)."""

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.integration

ELEMENT = {"square": "rect", "hex": "polygon"}


@pytest.mark.parametrize("shape", ["square", "hex"])
def test_clicking_labels_selects_prefectures(tile_grid_app: Page, shape: str):
    page = tile_grid_app
    for code in ("13", "37"):  # Tokyo, Kagawa
        # cells are drawn in code order, so cell n is prefecture n + 1
        box = page.locator(f"#{shape} svg {ELEMENT[shape]}").nth(int(code) - 1).bounding_box()
        assert box is not None
        # the center of the cell is where its label is drawn
        page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    expect(page.locator(f"#{shape}_value")).to_have_text("('13', '37')")
