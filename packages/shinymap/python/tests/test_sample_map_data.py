"""Validate the committed sample map JSON with the maintainer script's own checks (no network)."""

import importlib.util
from pathlib import Path

import pytest

from shinymap import StillLife, Wash, aes
from shinymap.outline import Outline
from shinymap.svg import Path as SvgPath

_PYTHON_DIR = Path(__file__).resolve().parents[1]
_SAMPLE_DIR = _PYTHON_DIR / "src" / "shinymap" / "outline" / "sample"
_ROOT = _PYTHON_DIR.parents[2]
_spec = importlib.util.spec_from_file_location(
    "sample_maps_finish", _ROOT / "scripts" / "sample_maps" / "finish.py"
)
assert _spec is not None and _spec.loader is not None
finish = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(finish)
common = finish.common

NAMES = ["world", "us_states", "japan"]


@pytest.mark.unit
@pytest.mark.parametrize("name", NAMES)
def test_committed_sample_json_is_valid(name):
    finish.validate(name, Outline.from_json(_SAMPLE_DIR / f"{name}.json"))


@pytest.mark.unit
@pytest.mark.parametrize("name", NAMES)
def test_committed_sample_json_renders(name):
    outline = Outline.from_json(_SAMPLE_DIR / f"{name}.json")
    svg = StillLife(Wash(shape=aes.Shape(fill_color="#ddd")).build(outline)).to_svg()
    assert svg and "<path" in svg


@pytest.mark.unit
def test_sample_json_total_size_within_budget():
    assert sum((_SAMPLE_DIR / f"{n}.json").stat().st_size for n in NAMES) <= 1_000_000


@pytest.mark.unit
def test_validate_rejects_a_missing_name():
    outline = Outline.from_json(_SAMPLE_DIR / "japan.json")
    del outline.metadata["names"]["ja"]["13"]
    with pytest.raises(ValueError, match="names"):
        finish.validate("japan", outline)


def _with_frame(outline, box):
    x0, y0, x1, y1 = box
    d = f"M {x0} {y0} {x1} {y0} {x1} {y1} {x0} {y1} Z"
    outline.regions["_inset_frames"] = [SvgPath(d=d)]  # type: ignore[arg-type]
    return outline


@pytest.mark.unit
def test_validate_rejects_frame_enclosing_an_unrelated_region():
    outline = Outline.from_json(_SAMPLE_DIR / "japan.json")
    (inset,) = common.frame_boxes(outline)
    tokyo = common.box(outline, "13")
    union = (
        min(inset[0], tokyo[0]),
        min(inset[1], tokyo[1]),
        max(inset[2], tokyo[2]),
        max(inset[3], tokyo[3]),
    )
    with pytest.raises(ValueError, match="overlaps the box of region"):
        finish.validate("japan", _with_frame(outline, union))


@pytest.mark.unit
def test_validate_rejects_frame_not_containing_its_region():
    outline = Outline.from_json(_SAMPLE_DIR / "japan.json")
    x0, y0, x1, y1 = common.box(outline, "47")
    with pytest.raises(ValueError, match="does not contain '47'"):
        finish.validate("japan", _with_frame(outline, (x0 + 1, y0, x1, y1)))


@pytest.mark.unit
def test_amami_islands_are_kagoshima_inside_the_okinawa_inset():
    # #251: Natural Earth codes the Amami Islands as Okinawa; the build makes them part of
    # Kagoshima ("46") and keeps them in the inset frame with Okinawa.
    outline = Outline.from_json(_SAMPLE_DIR / "japan.json")
    (frame,) = common.frame_boxes(outline)
    inside = [common.contains(frame, b) for b in common.element_boxes(outline, "46")]
    assert inside == [False, True]


@pytest.mark.unit
def test_validate_rejects_frame_leaving_out_a_part():
    outline = Outline.from_json(_SAMPLE_DIR / "japan.json")
    x0, y0, x1, y1 = common.box(outline, "47")
    with pytest.raises(ValueError, match="does not contain '46:amami'"):
        finish.validate("japan", _with_frame(outline, (x0 - 1, y0 - 1, x1 + 1, y1 + 1)))
