"""Tests for prefectures (spec 009)."""

from __future__ import annotations

import pytest
from shinymap.outline import load_sample

from shinymapjp import prefectures

pytestmark = pytest.mark.unit


def test_same_map_as_the_japan_sample() -> None:
    assert prefectures().to_dict() == load_sample("japan").to_dict()


def test_new_outline_on_each_call() -> None:
    first, second = prefectures(), prefectures()
    assert first is not second
    before = second.to_dict()
    first.metadata["names"]["ja"]["13"] = "changed"
    first.regions["13"].clear()
    assert second.to_dict() == before
