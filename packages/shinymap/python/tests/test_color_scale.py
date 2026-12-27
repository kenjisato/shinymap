"""Tests for aes.color scales."""

import math
from decimal import Decimal

import pytest

from shinymap.aes.color import (
    QUALITATIVE,
    SEQUENTIAL_BLUE,
    scale_continuous,
    scale_diverging,
    scale_qualitative,
    scale_sequential,
)
from shinymap.aes.color.neutral import NEUTRALS


class TestScaleSequentialCounts:
    """scale_sequential colors counts from the unified count model (SPEC)."""

    @pytest.mark.unit
    def test_unclicked_regions_get_palette_start(self):
        # A Count input only reports clicked regions; the rest are zero
        fills = scale_sequential({"b": 10}, ["a", "b"])
        assert fills == {"a": SEQUENTIAL_BLUE[0], "b": SEQUENTIAL_BLUE[-1]}

    @pytest.mark.unit
    def test_max_count_fixes_the_scale(self):
        fills = scale_sequential({"a": 5, "b": 20}, ["a", "b"], max_count=10)
        assert fills["b"] == SEQUENTIAL_BLUE[-1]
        assert fills["a"] not in (SEQUENTIAL_BLUE[0], SEQUENTIAL_BLUE[-1])

    @pytest.mark.unit
    def test_counts_have_no_no_data(self):
        # A missing key is 0, so no region is "no data", even with every count 0
        for counts in ({"b": 10}, {}, {"a": 0}):
            scale = scale_sequential(counts, ["a", "b"]).scale
            assert not scale.neutral_used
            assert scale.flat_color == SEQUENTIAL_BLUE[0]

    @pytest.mark.unit
    def test_neutral_color_is_not_a_parameter(self):
        with pytest.raises(TypeError, match="neutral_color"):
            scale_sequential({"a": 1}, ["a"], neutral_color="gray")  # type: ignore[call-arg]


class TestScaleContinuous:
    """scale_continuous colors data values; missing data stays neutral."""

    @pytest.mark.unit
    def test_floats_with_default_range(self):
        fills = scale_continuous({"a": 1.5, "b": 3.0, "c": 4.5}, ["a", "b", "c"])
        assert fills["a"] == SEQUENTIAL_BLUE[0]
        assert fills["c"] == SEQUENTIAL_BLUE[-1]
        assert fills["b"] not in (SEQUENTIAL_BLUE[0], SEQUENTIAL_BLUE[-1])

    @pytest.mark.unit
    def test_vmin_vmax_and_clamping(self):
        fills = scale_continuous({"a": -5.0, "b": 50.0}, ["a", "b"], vmin=0, vmax=10)
        assert fills == {"a": SEQUENTIAL_BLUE[0], "b": SEQUENTIAL_BLUE[-1]}

    @pytest.mark.unit
    def test_missing_none_and_nan_get_neutral(self):
        fills = scale_continuous({"a": 1.0, "b": None, "c": math.nan}, ["a", "b", "c", "d"])
        assert fills["b"] == fills["c"] == fills["d"] == NEUTRALS["fill"]

    @pytest.mark.unit
    def test_numpy_values(self):
        np = pytest.importorskip("numpy")
        fills = scale_continuous({"a": np.float64(0.0), "b": np.int64(4)}, ["a", "b"])
        assert fills == {"a": SEQUENTIAL_BLUE[0], "b": SEQUENTIAL_BLUE[-1]}

    @pytest.mark.unit
    def test_all_equal_values(self):
        fills = scale_continuous({"a": 2.0, "b": 2.0}, ["a", "b"])
        assert fills["a"] == fills["b"] == SEQUENTIAL_BLUE[-1]


NAN = float("nan")


class TestScaleDivergingMissing:
    """None and NaN are no value, in the no-data color, as in scale_continuous (#259)."""

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "values",
        [{"a": -2, "b": NAN, "c": 3}, {"b": NAN, "a": -2, "c": 3}, {"a": -2, "b": None, "c": 3}],
    )
    def test_nan_and_none_are_no_value(self, values):
        fills = scale_diverging(values, ["a", "b", "c"])
        assert fills == {"a": "#ef4444", "b": NEUTRALS["fill"], "c": "#3b82f6"}
        assert fills.scale.neutral == NEUTRALS["fill"] and fills.scale.neutral_used

    @pytest.mark.unit
    def test_no_data_color_is_not_the_mid_color(self):
        fills = scale_diverging({"a": 0}, ["a", "b"], mid_color="white")
        assert fills == {"a": "white", "b": NEUTRALS["fill"]}

    @pytest.mark.unit
    def test_no_values_at_all(self):
        fills = scale_diverging({"a": NAN}, ["a", "b"])
        assert fills == {"a": NEUTRALS["fill"], "b": NEUTRALS["fill"]}


class TestScaleQualitativeCategories:
    """Names or numbers, sorted; None and NaN are no category (#259)."""

    @pytest.mark.unit
    def test_numbers_sorted_by_value(self):
        fills = scale_qualitative({"a": 2, "b": 10, "c": 1}, ["a", "b", "c"])
        assert [c for c, _ in fills.scale.categories] == [1, 2, 10]
        assert fills == {"a": QUALITATIVE[1], "b": QUALITATIVE[2], "c": QUALITATIVE[0]}

    @pytest.mark.unit
    def test_nan_and_none_are_no_category(self):
        fills = scale_qualitative({"a": "x", "b": NAN, "c": None}, ["a", "b", "c"])
        assert fills == {"a": QUALITATIVE[0], "b": NEUTRALS["fill"], "c": NEUTRALS["fill"]}
        assert fills.scale.neutral_used

    @pytest.mark.unit
    def test_names_and_numbers_mixed_raise(self):
        with pytest.raises(ValueError, match="all names .* or all numbers"):
            scale_qualitative({"a": "x", "b": 1}, ["a", "b"])


@pytest.mark.unit
@pytest.mark.parametrize("scale", [scale_continuous, scale_diverging])
def test_decimal_nan_is_no_value(scale):
    fills = scale({"a": -1.0, "b": Decimal("NaN"), "c": 2.0}, ["a", "b", "c"])
    assert fills["b"] == NEUTRALS["fill"]
    assert fills.scale.neutral_used


@pytest.mark.unit
def test_decimal_categories_are_numbers():
    fills = scale_qualitative({"a": Decimal("2"), "b": Decimal("1")}, ["a", "b"])
    assert [c for c, _ in fills.scale.categories] == [Decimal("1"), Decimal("2")]
