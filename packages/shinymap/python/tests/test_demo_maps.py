"""Tests for `load_demo` (the data files are validated in test_demo_map_data.py)."""

import re

import pytest

from shinymap import input_map
from shinymap.outline import Outline, load_demo

NAMES = ["world", "us_states", "japan"]
COUNTS = {"us_states": 51, "japan": 47}
ID_SHAPE = {"world": r"[A-Z]{3}", "us_states": r"[A-Z]{2}", "japan": r"\d{2}"}


@pytest.mark.unit
@pytest.mark.parametrize("name", NAMES)
def test_load_demo_ids_and_names(name):
    outline = load_demo(name)
    assert isinstance(outline, Outline)
    ids = list(outline.main_regions())
    if name in COUNTS:
        assert len(ids) == COUNTS[name]
    else:
        assert len(ids) > 100
    assert all(re.fullmatch(ID_SHAPE[name], i) for i in ids)
    assert set(outline.metadata["names"]["en"]) == set(ids)


@pytest.mark.unit
def test_load_demo_japan_ids_and_ja_names():
    outline = load_demo("japan")
    assert sorted(outline.main_regions()) == [f"{i:02d}" for i in range(1, 48)]
    assert set(outline.metadata["names"]["ja"]) == set(outline.main_regions())
    assert outline.metadata["names"]["ja"]["13"] == "東京都"


@pytest.mark.unit
@pytest.mark.parametrize("name", ["japan", "us_states"])
def test_load_demo_has_inset_frames_overlay(name):
    outline = load_demo(name)
    assert "_inset_frames" in outline.overlay_ids()
    assert "_inset_frames" not in outline.main_regions()


@pytest.mark.unit
def test_load_demo_world_has_no_inset_frames():
    assert "_inset_frames" not in load_demo("world").regions


@pytest.mark.unit
@pytest.mark.parametrize("name", NAMES)
def test_load_demo_renders_through_input_map(name):
    assert input_map("region", load_demo(name), mode="single") is not None


@pytest.mark.unit
def test_load_demo_unknown_name_lists_valid_names():
    with pytest.raises(ValueError) as exc:
        load_demo("mars")  # type: ignore[arg-type]
    message = str(exc.value)
    assert "mars" in message
    assert all(n in message for n in NAMES)


@pytest.mark.unit
def test_load_demo_returns_independent_copies():
    first = load_demo("japan")
    first.metadata["names"]["en"]["13"] = "changed"
    first.regions.pop("01")
    second = load_demo("japan")
    assert second.metadata["names"]["en"]["13"] == "Tokyo"
    assert "01" in second.regions
