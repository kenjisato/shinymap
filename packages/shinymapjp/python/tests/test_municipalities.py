"""Tests for municipalities (spec 010)."""

from __future__ import annotations

import csv
from importlib import resources

import pytest

from shinymapjp import municipalities

pytestmark = pytest.mark.unit

PREFS = [f"{i:02d}" for i in range(1, 48)]
KINKI = ["25", "26", "27", "28", "29", "30"]
ISLAND_PREFS = ["13", "46", "47"]
CONTRACT_KEYS = {
    "names", "source", "source_url", "edition", "license", "credit", "id_scheme",
    "generated_by", "viewBox",
}  # fmt: skip


def _index() -> dict[str, set[str]]:
    text = resources.files("shinymapjp").joinpath("data", "municipalities", "index.csv")
    out: dict[str, set[str]] = {}
    for row in csv.DictReader(text.read_text("utf-8").splitlines()):
        out.setdefault(row["pref"], set()).add(row["code"])
    return out


INDEX = _index()


def _ids(outline) -> set[str]:
    return set(outline.main_regions())


def _contains(outer, inner) -> bool:
    ox, oy, ow, oh = outer
    ix, iy, iw, ih = inner
    return ox <= ix and oy <= iy and ix + iw <= ox + ow and iy + ih <= oy + oh


@pytest.mark.parametrize("pref", PREFS)
def test_every_prefecture_has_exactly_its_municipalities(pref: str) -> None:
    outline = municipalities(pref)
    assert _ids(outline) == INDEX[pref]
    assert set(outline.metadata["names"]["ja"]) == INDEX[pref]
    assert CONTRACT_KEYS <= set(outline.metadata)


def test_a_list_joins_the_prefectures() -> None:
    kinki = municipalities(KINKI)
    assert _ids(kinki) == set().union(*(INDEX[p] for p in KINKI))
    assert len(_ids(kinki)) == 245
    assert set(kinki.metadata["names"]["ja"]) == _ids(kinki)
    for p in KINKI:
        assert _contains(kinki.viewbox(), municipalities(p).viewbox())


def test_order_of_the_list_does_not_matter() -> None:
    assert municipalities(["29", "27"]).to_dict() == municipalities(["27", "29"]).to_dict()


def test_a_one_item_list_is_the_single_map() -> None:
    assert _ids(municipalities(["27"])) == _ids(municipalities("27"))


@pytest.mark.parametrize("pref", ISLAND_PREFS)
def test_island_placements(pref: str) -> None:
    inset = municipalities(pref)
    in_place = municipalities(pref, islands="in_place")
    omit = municipalities(pref, islands="omit")
    groups = {c for codes in in_place.metadata["island_groups"].values() for c in codes}
    assert inset.overlay_ids() == ["_inset_frames"]
    assert in_place.overlay_ids() == [] and omit.overlay_ids() == []
    assert _ids(inset) == _ids(in_place) == INDEX[pref]
    assert _ids(omit) == INDEX[pref] - groups
    assert groups and groups <= INDEX[pref]
    assert _contains(in_place.viewbox(), omit.viewbox())


@pytest.mark.parametrize("pref", ["01", "27", "42"])
def test_islands_change_nothing_elsewhere(pref: str) -> None:
    first = municipalities(pref).to_dict()
    assert municipalities(pref, islands="in_place").to_dict() == first
    assert _ids(municipalities(pref, islands="omit")) == INDEX[pref]


def test_inset_with_a_list_is_an_error_only_with_island_prefectures() -> None:
    with pytest.raises(ValueError, match="single prefecture"):
        municipalities(["13", "14"])
    kanto = municipalities(["13", "14"], islands="omit")
    assert _ids(kanto) == (INDEX["13"] | INDEX["14"]) - set(
        c for codes in kanto.metadata["island_groups"].values() for c in codes
    )
    assert _ids(municipalities(KINKI, islands="in_place")) == _ids(municipalities(KINKI))


def test_credit_and_edition() -> None:
    md = municipalities("27").metadata
    assert "R 7JHf 351" in md["credit"] and "2026年1月1日時点" in md["credit"]
    assert md["edition"] == "2026-01-01"
    assert md["license"] == "CC BY 4.0"


@pytest.mark.parametrize("bad", ["48", "1", "00", 27, [], ["27", "27"], ["27", "99"], None])
def test_bad_pref_is_an_error(bad) -> None:
    with pytest.raises(ValueError):
        municipalities(bad)


def test_bad_islands_is_an_error() -> None:
    with pytest.raises(ValueError, match="islands"):
        municipalities("27", islands="drop")  # type: ignore[arg-type]


def test_new_outline_on_each_call() -> None:
    first, second = municipalities("27"), municipalities("27")
    assert first is not second
    before = second.to_dict()
    first.metadata["names"]["ja"]["27128"] = "changed"
    first.regions["27128"].clear()
    assert second.to_dict() == before
