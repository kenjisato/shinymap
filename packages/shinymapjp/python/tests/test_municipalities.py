"""Tests for municipalities (spec 010)."""

from __future__ import annotations

import csv
from importlib import resources

import pytest

from shinymapjp import municipalities, municipality_codes
from shinymapjp._municipalities import PREF_CODES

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
    in_place = municipalities(pref, distant_islands="in_place")
    omit = municipalities(pref, distant_islands="omit")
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
    assert municipalities(pref, distant_islands="in_place").to_dict() == first
    assert municipalities(pref, distant_islands="omit").to_dict() == first


KANTO = ["08", "09", "10", "11", "12", "13", "14"]
KYUSHU_OKINAWA = ["40", "41", "42", "43", "44", "45", "46", "47"]


def _frames(outline) -> list[tuple[float, float, float, float]]:
    (frames,) = outline.regions["_inset_frames"]
    nums = [float(n) for n in str(frames.d).replace("M", " ").replace("Z", " ").split()]
    return [(nums[i], nums[i + 1], nums[i + 4], nums[i + 5]) for i in range(0, len(nums), 8)]


def _overlaps(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


@pytest.mark.parametrize("prefs", [KANTO, ["13", "46", "47"]])
def test_in_a_list_only_tokyos_groups_move(prefs: list[str]) -> None:
    inset = municipalities(prefs)
    in_place = municipalities(prefs, distant_islands="in_place")
    assert _ids(inset) == _ids(in_place) == set().union(*(INDEX[p] for p in prefs))
    assert inset.overlay_ids() == ["_inset_frames"]
    assert "_inset_frames" in inset.metadata["lines_as_path"]
    groups = [c for c in inset.metadata["island_groups"].values() if c[0].startswith("13")]
    frames = _frames(inset)
    assert len(frames) == len(groups)
    for codes, frame in zip(groups, frames, strict=True):
        for rid in inset.main_regions():
            box = inset.regions[rid][0].bounds()
            if rid in codes:
                assert frame[0] <= box[0] and box[2] <= frame[2]
            else:
                assert not _overlaps(frame, box), (frame, rid)


@pytest.mark.parametrize("prefs", [KINKI, KYUSHU_OKINAWA])
def test_a_list_without_tokyo_has_no_frames(prefs: list[str]) -> None:
    inset = municipalities(prefs)
    assert inset.overlay_ids() == []
    assert inset.to_dict() == municipalities(prefs, distant_islands="in_place").to_dict()


def test_kanto_with_insets_is_compact() -> None:
    _, _, w, h = municipalities(KANTO).viewbox()
    _, _, w_true, h_true = municipalities(KANTO, distant_islands="in_place").viewbox()
    assert w < w_true / 4 and h < h_true / 3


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
        municipalities("27", distant_islands="drop")  # type: ignore[arg-type]


def test_new_outline_on_each_call() -> None:
    first, second = municipalities("27"), municipalities("27")
    assert first is not second
    before = second.to_dict()
    first.metadata["names"]["ja"]["27128"] = "changed"
    first.regions["27128"].clear()
    assert second.to_dict() == before


def _wards() -> dict[str, list[str]]:
    text = resources.files("shinymapjp").joinpath("data", "municipalities", "index.csv")
    out: dict[str, list[str]] = {}
    for row in csv.DictReader(text.read_text("utf-8").splitlines()):
        if row["parent"]:
            out.setdefault(row["parent"], []).append(row["code"])
    return out


WARDS = _wards()


def _expected(pref: str, wards: str) -> set[str]:
    merged = {p: m for p, m in WARDS.items() if p[:2] == pref}
    if wards == "special":
        merged.pop("13100", None)
    if wards == "all":
        merged = {}
    return (INDEX[pref] - {w for m in merged.values() for w in m}) | set(merged)


@pytest.mark.parametrize("wards", ["all", "special", "none"])
@pytest.mark.parametrize("pref", PREFS)
def test_wards_choose_which_wards_are_regions(pref: str, wards: str) -> None:
    outline = municipalities(pref, wards=wards)
    assert _ids(outline) == _expected(pref, wards)
    assert set(outline.metadata["names"]["ja"]) == _ids(outline)
    assert outline.metadata.get("wards") == (
        {p: m for p, m in WARDS.items() if p[:2] == pref} or None
    )


def test_wards_in_osaka_and_tokyo() -> None:
    osaka = municipalities("27", wards="special")
    names = osaka.metadata["names"]["ja"]
    assert (names["27100"], names["27140"], len(_ids(osaka))) == ("大阪市", "堺市", 43)
    assert municipalities("27", wards="none").to_dict() == osaka.to_dict()
    assert _ids(municipalities("13", wards="special")) == INDEX["13"]
    tokyo = municipalities("13", wards="none")
    assert tokyo.metadata["names"]["ja"]["13100"] == "特別区部"
    assert tokyo.overlay_ids() == ["_inset_frames"]  # the inset is kept
    assert tokyo.metadata["viewBox"] == municipalities("13").metadata["viewBox"]


def test_wards_with_a_list() -> None:
    kinki = municipalities(KINKI, wards="special")
    assert {"26100", "27100", "27140", "28100"} <= _ids(kinki)
    assert len(_ids(kinki)) == 198
    assert set(kinki.metadata["wards"]) == {"26100", "27100", "27140", "28100"}
    kanto = municipalities(["11", "12", "13", "14"], distant_islands="omit", wards="none")
    assert {"11100", "12100", "13100", "14100", "14130", "14150"} <= _ids(kanto)


def test_bad_wards_is_an_error() -> None:
    with pytest.raises(ValueError, match="wards must be one of"):
        municipalities("27", wards="city")  # type: ignore[arg-type]


# --- municipality_codes() (#265) ---------------------------------------------


@pytest.mark.parametrize("wards", ["all", "special", "none"])
def test_municipality_codes_cover_every_region_and_name(wards) -> None:
    rows = {r["code"]: r for r in municipality_codes()}
    outline = municipalities(PREF_CODES, wards=wards)
    for code in outline.main_regions():
        assert rows[code]["name"] == outline.metadata["names"]["ja"][code]
        assert rows[code]["pref"] == code[:2]


def test_municipality_codes_rows_and_pref() -> None:
    rows = municipality_codes(["27", "13"])
    assert {r["pref"] for r in rows} == {"13", "27"}
    assert [r["code"] for r in rows] == sorted(r["code"] for r in rows)
    by_code = {r["code"]: r for r in rows}
    assert by_code["27128"] == {
        "code": "27128",
        "pref": "27",
        "name": "大阪市中央区",
        "parent": "27100",
    }
    assert by_code["13100"]["parent"] == "" and by_code["13101"]["parent"] == "13100"
    with pytest.raises(ValueError):
        municipality_codes("48")


# --- prefecture_borders=True (#265) ------------------------------------------


@pytest.mark.parametrize(
    ("pref", "kwargs"),
    [
        (["25", "26", "27", "28", "29", "30"], {}),
        ("13", {}),  # Tokyo's inset frames stay in the overlay
        ("13", {"distant_islands": "in_place"}),
        ("27", {"wards": "none"}),
    ],
)
def test_prefecture_borders_are_overlay_lines_in_a_group(pref, kwargs) -> None:
    plain = municipalities(pref, **kwargs)
    with_borders = municipalities(pref, prefecture_borders=True, **kwargs)
    codes = [pref] if isinstance(pref, str) else pref
    lines = [f"_pref_{c}" for c in codes]
    assert with_borders.main_regions() == plain.main_regions()
    assert with_borders.viewbox() == plain.viewbox()
    assert sorted(with_borders.groups()["prefecture_borders"]) == sorted(lines)
    assert set(with_borders.overlay_ids()) == set(plain.overlay_ids()) | set(lines)
    assert set(lines) <= set(with_borders.metadata["lines_as_path"])


def test_prefecture_borders_follow_prefectures() -> None:
    from shinymapjp import prefectures

    outline = municipalities("27", prefecture_borders=True, distant_islands="omit")
    assert outline.regions["_pref_27"] == prefectures("27", distant_islands="omit").regions["27"]
