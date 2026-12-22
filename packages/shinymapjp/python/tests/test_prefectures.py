"""Tests for prefectures (spec 009; source="n03": spec 012)."""

from __future__ import annotations

import pytest
from shinymap.outline import load_sample

from shinymapjp import municipalities, prefectures

pytestmark = pytest.mark.unit

PREFS = [f"{i:02d}" for i in range(1, 48)]
ISLANDS = ["inset", "in_place", "omit"]
KINKI = ["25", "26", "27", "28", "29", "30"]
KANTO = ["08", "09", "10", "11", "12", "13", "14"]
KYUSHU_OKINAWA = ["40", "41", "42", "43", "44", "45", "46", "47"]
FRAMES = "_inset_frames"


def test_same_map_as_the_japan_sample() -> None:
    assert prefectures().to_dict() == load_sample("japan").to_dict()
    assert prefectures(source="natural_earth").to_dict() == load_sample("japan").to_dict()


def test_new_outline_on_each_call() -> None:
    first, second = prefectures(), prefectures()
    assert first is not second
    before = second.to_dict()
    first.metadata["names"]["ja"]["13"] = "changed"
    first.regions["13"].clear()
    assert second.to_dict() == before


@pytest.mark.parametrize("islands", ISLANDS)
@pytest.mark.parametrize("pref", PREFS)
def test_n03_matches_the_municipality_map(pref: str, islands: str) -> None:
    outline = prefectures(pref, source="n03", distant_islands=islands)
    muni = municipalities(pref, distant_islands=islands)
    assert outline.metadata["viewBox"] == muni.metadata["viewBox"]  # SC-001
    assert list(outline.main_regions()) == [pref]
    assert outline.overlay_ids() == muni.overlay_ids()
    if FRAMES in muni.regions:
        assert outline.regions[FRAMES] == muni.regions[FRAMES]
    assert outline.metadata.get("island_groups") == muni.metadata.get("island_groups")


@pytest.mark.parametrize("islands", ISLANDS)
@pytest.mark.parametrize("prefs", [KINKI, KANTO, KYUSHU_OKINAWA, PREFS])
def test_n03_list_matches_the_municipality_map(prefs: list[str], islands: str) -> None:
    outline = prefectures(prefs, source="n03", distant_islands=islands)
    muni = municipalities(prefs, distant_islands=islands)
    assert outline.metadata["viewBox"] == muni.metadata["viewBox"]
    assert sorted(outline.main_regions()) == sorted(prefs)
    assert outline.overlay_ids() == muni.overlay_ids()
    assert outline.metadata.get("island_groups") == muni.metadata.get("island_groups")
    if FRAMES in muni.regions:
        assert outline.regions[FRAMES] == muni.regions[FRAMES]


def test_a_list_reads_no_municipality_file(monkeypatch) -> None:
    from shinymapjp import _prefectures

    loaded: list[str] = []
    real = _prefectures._load
    monkeypatch.setattr(_prefectures, "_load", lambda name: loaded.append(name) or real(name))
    prefectures(KYUSHU_OKINAWA, source="n03")
    assert loaded == ["prefectures.json"]
    loaded.clear()
    prefectures(KANTO, source="n03")  # Tokyo's insets: its list frames, one small file
    assert sorted(loaded) == [
        "13_inset_list.json",
        "prefectures.json",
        "prefectures_inset_list.json",
    ]


def test_n03_default_is_all_47_with_insets() -> None:
    outline = prefectures(source="n03")
    assert sorted(outline.main_regions()) == PREFS
    assert outline.to_dict() == prefectures(PREFS, source="n03", distant_islands="inset").to_dict()


def test_omit_keeps_tokyo_without_its_islands() -> None:
    kept = prefectures("13", source="n03", distant_islands="in_place")
    omitted = prefectures("13", source="n03", distant_islands="omit")
    assert len(omitted.regions["13"]) < len(kept.regions["13"])
    assert omitted.viewbox()[2] < kept.viewbox()[2]


def test_n03_metadata() -> None:
    md = prefectures(KINKI, source="n03").metadata
    assert md["names"]["ja"]["27"] == "大阪府"
    english = load_sample("japan").metadata["names"]["en"]
    assert md["names"]["en"] == {code: english[code] for code in KINKI}
    assert sorted(md["names"]["ja"]) == KINKI
    assert "R 7JHf 351" in md["credit"]
    assert md["license"] == "CC BY 4.0"
    assert md["edition"] == "2026-01-01"
    assert "JIS X 0401" in md["id_scheme"]
    assert ":" not in str(md["id_scheme"])


def test_n03_new_outline_on_each_call() -> None:
    first, second = prefectures("27", source="n03"), prefectures("27", source="n03")
    assert first is not second
    first.regions["27"].clear()
    assert second.regions["27"]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pref": ["27"], "source": "natural_earth"},
        {"distant_islands": "omit", "source": "natural_earth"},
    ],
)
def test_natural_earth_takes_no_pref_or_islands(kwargs) -> None:
    with pytest.raises(ValueError, match='source="n03"'):
        prefectures(**kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"source": "gsi"},
        {"pref": "48", "source": "n03"},
        {"pref": [], "source": "n03"},
        {"pref": ["27", "27"], "source": "n03"},
        {"pref": "27", "source": "n03", "distant_islands": "far"},
        {"pref": ["25", "26"], "source": "n03", "distant_islands": "far"},
        {"source": "n03", "distant_islands": "far"},
    ],
)
def test_bad_input_is_an_error(kwargs) -> None:
    with pytest.raises(ValueError):
        prefectures(**kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [{"pref": "27"}, {"pref": ["25", "27"]}, {"distant_islands": "omit"}],
)
def test_pref_or_islands_without_source_select_n03(kwargs) -> None:
    assert prefectures(**kwargs).to_dict() == prefectures(**kwargs, source="n03").to_dict()


def test_no_arguments_stay_natural_earth() -> None:
    assert prefectures().to_dict() == load_sample("japan").to_dict()
