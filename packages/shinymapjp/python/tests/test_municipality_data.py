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


@pytest.fixture(scope="module")
def wards() -> dict[str, dict[str, list[str]]]:
    return finish.read_wards(_DATA / "index.csv")


WHOLE_PREFS = sorted({code[:2] for code in finish.PARENTS.values()})


@pytest.mark.parametrize("pref", PREFS)
def test_each_prefecture_file_is_valid(pref: str, index, wards) -> None:
    outline = Outline.from_json(_DATA / f"{pref}.json")
    finish.validate(pref, outline, index, wards, inset_map=False)


INSET_FILES = [(p, f"{p}_inset.json") for p in sorted(finish.ISLAND_GROUPS)]
INSET_FILES += [(p, f) for p, f in finish.LIST_INSET_FILES.items() if (p, f) not in INSET_FILES]


@pytest.mark.parametrize(("pref", "filename"), INSET_FILES)
def test_each_inset_file_is_valid(pref: str, filename: str, index, wards) -> None:
    outline = Outline.from_json(_DATA / filename)
    finish.validate(pref, outline, index, wards, inset_map=True)


def _list_maps(**override: str) -> dict[str, Outline]:
    files = {p: f"{p}.json" for p in PREFS} | finish.LIST_INSET_FILES | override
    return {p: Outline.from_json(_DATA / f) for p, f in files.items()}


def test_list_insets_clear_all_of_japan() -> None:
    assert finish.LIST_INSET_FILES == {"13": "13_inset_list.json"}
    finish.check_list_frames(_list_maps())


def test_tokyos_single_inset_lies_over_chiba_and_ibaraki() -> None:
    with pytest.raises(ValueError, match=r"overlaps the box of (08|12)"):
        finish.check_list_frames(_list_maps(**{"13": "13_inset.json"}))


@pytest.mark.parametrize("pref", WHOLE_PREFS)
def test_each_wholes_file_is_valid(pref: str, wards) -> None:
    wholes = Outline.from_json(_DATA / f"{pref}_wholes.json")
    finish.validate_wholes(pref, wholes, Outline.from_json(_DATA / f"{pref}.json"), wards)


def test_only_the_expected_files() -> None:
    expected = (
        {f"{p}.json" for p in PREFS}
        | {f"{p}_inset.json" for p in finish.ISLAND_GROUPS}
        | {f"{p}_wholes.json" for p in WHOLE_PREFS}
        | {"13_inset_list.json"}
        | set(finish.PREFECTURE_FILES.values())
    )
    assert {p.name for p in _DATA.glob("*.json")} == expected
    assert len(WHOLE_PREFS) == 16


def test_wards_are_the_twenty_designated_cities_and_tokyos_special_wards(index, wards) -> None:
    parents = {code: members for by_pref in wards.values() for code, members in by_pref.items()}
    assert sorted(parents) == sorted(finish.PARENTS.values())
    # Ward counts as of 2026-01-01, independent of the build (浜松市: 3 wards since 2024).
    assert {code: len(members) for code, members in parents.items()} == {
        "01100": 10, "04100": 5, "11100": 10, "12100": 6, "13100": 23, "14100": 18,
        "14130": 7, "14150": 3, "15100": 8, "22100": 3, "22130": 3, "23100": 16,
        "26100": 11, "27100": 24, "27140": 7, "28100": 9, "33100": 4, "34100": 8,
        "40100": 7, "40130": 7, "43100": 5,
    }  # fmt: skip
    # A ward's code follows its city's (27141-27147 for 堺市 27140); its name starts with
    # the city's name, and Tokyo's are its special wards.
    names = {c: n for by_pref in index.values() for c, n in by_pref}
    cities = {code: name for name, code in finish.PARENTS.items()}
    for code, members in parents.items():
        for ward in members:
            assert int(code) < int(ward) < int(code) + 30
            if code == "13100":
                assert names[ward].endswith("区") and ward <= "13123"
            else:
                assert names[ward].startswith(cities[code]) and names[ward].endswith("区")


def test_index_has_every_municipality_once() -> None:
    with open(_DATA / "index.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    codes = [r["code"] for r in rows]
    assert len(codes) == 1898 == len(set(codes))
    assert all(
        re.fullmatch(r"\d{5}", c) and c[:2] == r["pref"] for c, r in zip(codes, rows, strict=True)
    )
    assert not [c for c in codes if c.endswith("000")]  # 所属未定地 is not a municipality


def _vertices(pref: str, *, file: str = "{}.json", ids=None) -> set[tuple[str, str]]:
    outline = Outline.from_json(_DATA / file.format(pref))
    out: set[tuple[str, str]] = set()
    for rid in outline.main_regions() if ids is None else ids:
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


@pytest.mark.parametrize("code", sorted(finish.PARENTS.values()))
def test_a_whole_is_drawn_from_its_wards_lines(code: str, wards) -> None:
    """Dissolved after simplifying: a whole's vertices are its wards' and meet its neighbors'."""
    pref = code[:2]
    members = wards[pref][code]
    whole = _vertices(pref, file="{}_wholes.json", ids=[code])
    others = set(Outline.from_json(_DATA / f"{pref}.json").main_regions()) - set(members)
    assert whole <= _vertices(pref, ids=members)
    assert len(whole & _vertices(pref, ids=sorted(others))) > 20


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


def test_frame_check_rejects_a_frame_over_the_mainland(index, wards) -> None:
    outline = Outline.from_json(_DATA / "47_inset.json")
    x0, y0, x1, y1 = finish._box(outline, "47201")  # 那覇市, on the main island
    bad = outline.to_dict()
    bad["_inset_frames"] = [
        {"type": "path", "d": f"M {x0} {y0} {x1} {y0} {x1} {y1} {x0} {y1} Z " * 2}
    ]
    with pytest.raises(ValueError, match="inset frame"):
        finish.validate("47", Outline.from_dict(bad), index, wards, inset_map=True)


# Spec 012: prefecture outlines dissolved from the same simplified municipalities


def _group_part(pref: str, group: str) -> str:
    return f"{pref}:{group}"


PARTS = PREFS + [_group_part(p, g) for p, groups in finish.ISLAND_GROUPS.items() for g in groups]


@pytest.mark.parametrize("kind", sorted(finish.PREFECTURE_FILES))
def test_each_prefecture_parts_file_is_valid(kind: str, index) -> None:
    outline = Outline.from_json(_DATA / finish.PREFECTURE_FILES[kind])
    finish.validate_prefectures(kind, outline, index)


def test_prefecture_parts_are_every_prefecture_and_group() -> None:
    in_place = Outline.from_json(_DATA / finish.PREFECTURE_FILES["in_place"])
    assert sorted(in_place.main_regions()) == sorted(PARTS)
    moved = Outline.from_json(_DATA / finish.PREFECTURE_FILES["inset"])
    assert sorted(moved.main_regions()) == sorted(p for p in PARTS if ":" in p)
    listed = Outline.from_json(_DATA / finish.PREFECTURE_FILES["inset_list"])
    assert sorted(listed.main_regions()) == [
        _group_part("13", g) for g in sorted(finish.ISLAND_GROUPS["13"])
    ]


def _part_vertices(kind: str, part: str) -> set[tuple[str, str]]:
    return _vertices("", file=finish.PREFECTURE_FILES[kind], ids=[part])


@pytest.mark.parametrize("pref", PREFS)
def test_a_prefecture_is_drawn_from_its_municipalities_lines(pref: str) -> None:
    """Dissolved after simplifying: every border vertex is one of its municipalities'."""
    parts = [pref] + [_group_part(pref, g) for g in finish.ISLAND_GROUPS.get(pref, {})]
    drawn = set().union(*(_part_vertices("in_place", p) for p in parts))
    assert drawn <= _vertices(pref)
    assert len(drawn) > 20


@pytest.mark.parametrize(
    ("kind", "pref", "group"),
    [("inset", p, g) for p, groups in finish.ISLAND_GROUPS.items() for g in groups]
    + [("inset_list", "13", g) for g in finish.ISLAND_GROUPS["13"]],
)
def test_moved_groups_match_the_moved_municipalities(kind: str, pref: str, group: str) -> None:
    file = "{}_inset.json" if kind == "inset" else finish.LIST_INSET_FILES[pref]
    codes = finish.ISLAND_GROUPS[pref][group]
    moved = _part_vertices(kind, _group_part(pref, group))
    assert moved
    assert moved <= _vertices(pref, file=file, ids=codes)
