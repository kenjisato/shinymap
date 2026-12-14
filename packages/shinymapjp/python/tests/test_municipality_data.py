"""Check the committed municipality data with the build script's checks (spec 010, no network)."""

from __future__ import annotations

import csv
import importlib.util
import re
import tomllib
from itertools import combinations
from pathlib import Path

import pytest
from shinymap.outline import Outline

pytestmark = pytest.mark.unit

_PYTHON_DIR = Path(__file__).resolve().parents[1]
_DATA = _PYTHON_DIR / "src" / "shinymapjp" / "data" / "municipalities"
_ROOT = _PYTHON_DIR.parents[2]
_spec = importlib.util.spec_from_file_location(
    "municipalities_finish", _ROOT / "scripts" / "municipalities" / "finish.py"
)
assert _spec is not None and _spec.loader is not None
finish = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(finish)

PREFS = [f"{i:02d}" for i in range(1, 48)]
KINKI = ["25", "26", "27", "28", "29", "30"]


@pytest.fixture(scope="module")
def index() -> dict[str, list[tuple[str, str]]]:
    return finish.read_index(_DATA / "index.csv")


@pytest.mark.parametrize("pref", PREFS)
def test_each_prefecture_file_is_valid(pref: str, index) -> None:
    finish.validate(pref, Outline.from_json(_DATA / f"{pref}.json"), index, inset_map=False)


@pytest.mark.parametrize("pref", sorted(finish.ISLAND_GROUPS))
def test_each_inset_file_is_valid(pref: str, index) -> None:
    finish.validate(pref, Outline.from_json(_DATA / f"{pref}_inset.json"), index, inset_map=True)


def test_only_the_expected_files() -> None:
    expected = {f"{p}.json" for p in PREFS} | {f"{p}_inset.json" for p in finish.ISLAND_GROUPS}
    assert {p.name for p in _DATA.glob("*.json")} == expected


def test_index_has_every_municipality_once() -> None:
    with open(_DATA / "index.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    codes = [r["code"] for r in rows]
    assert len(codes) == 1898 == len(set(codes))
    assert all(
        re.fullmatch(r"\d{5}", c) and c[:2] == r["pref"] for c, r in zip(codes, rows, strict=True)
    )
    assert not [c for c in codes if c.endswith("000")]  # 所属未定地 is not a municipality


def _vertices(pref: str) -> set[tuple[str, str]]:
    outline = Outline.from_json(_DATA / f"{pref}.json")
    out: set[tuple[str, str]] = set()
    for rid in outline.main_regions():
        for e in outline.regions[rid]:
            nums = re.findall(r"-?\d+(?:\.\d+)?", str(e.d))  # type: ignore[union-attr]
            out.update(zip(nums[0::2], nums[1::2], strict=True))
    return out


def test_kinki_prefectures_share_their_borders() -> None:
    """One projection and one simplification: neighbors share border vertices exactly."""
    vertices = {p: _vertices(p) for p in KINKI}
    neighbors = {("25", "26"), ("26", "27"), ("26", "28"), ("26", "29"), ("27", "28"),
                 ("27", "29"), ("27", "30"), ("29", "30")}  # fmt: skip
    for a, b in combinations(KINKI, 2):
        shared = len(vertices[a] & vertices[b])
        if (a, b) in neighbors:
            assert shared > 20, (a, b, shared)


def test_data_stays_small() -> None:
    size = sum(p.stat().st_size for p in _DATA.iterdir())
    assert size < 8_000_000  # SC-004


def test_license_files_ship() -> None:
    pyproject = tomllib.loads((_PYTHON_DIR / "pyproject.toml").read_text(encoding="utf-8"))
    project = pyproject["project"]
    assert project["license"] == "MIT AND CC-BY-4.0"
    for path in project["license-files"]:
        assert (_PYTHON_DIR / path).is_file(), path
    assert "src/shinymapjp/data/municipalities/NOTICE.md" in project["license-files"]
    notice = (_DATA / "NOTICE.md").read_text(encoding="utf-8")
    assert finish.CREDIT in notice
    assert "surveying" in notice


def test_frame_check_rejects_a_frame_over_the_mainland(index) -> None:
    outline = Outline.from_json(_DATA / "47_inset.json")
    x0, y0, x1, y1 = finish._box(outline, "47201")  # 那覇市, on the main island
    bad = outline.to_dict()
    bad["_inset_frames"] = [
        {"type": "path", "d": f"M {x0} {y0} {x1} {y0} {x1} {y1} {x0} {y1} Z " * 2}
    ]
    with pytest.raises(ValueError, match="inset frame"):
        finish.validate("47", Outline.from_dict(bad), index, inset_map=True)
