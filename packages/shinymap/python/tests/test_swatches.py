"""swatches(): one sample per kind of region and state (#143)."""

import re

from shinymap import StillLife, Wash, aes, default_wash, swatches
from shinymap._swatches import _SAMPLES, _columns
from shinymap.mode import Count, Cycle, Display, Multiple, Single

INDEXED_3 = aes.Indexed(fill_color=["white", "lightblue", "steelblue"])


def labels(mode):
    return [label for _, label in _columns(mode)]


class TestColumns:
    def test_selection_modes(self):
        for mode in (Single(), Multiple()):
            assert labels(mode) == ["not selected", "selected"]

    def test_cycle_shows_every_state(self):
        assert labels(Cycle(n=4)) == ["0", "1", "2", "3"]

    def test_count_without_indexed_stops_after_one(self):
        assert labels(Count()) == ["0", "1", "≥ 2"]

    def test_count_shows_where_indexed_stops(self):
        assert _columns(Count(aes=INDEXED_3)) == [(0, "0"), (1, "1"), (2, "2"), (3, "≥ 3")]

    def test_count_max_count(self):
        assert labels(Count(aes=INDEXED_3, max_count=1)) == ["0", "1", "≥ 2"]

    def test_display_shows_each_index(self):
        assert labels(Display(aes=INDEXED_3)) == ["0", "1", "2"]


class TestSvg:
    def test_one_cell_per_kind_state_and_value(self):
        svg_text = swatches(Cycle(n=4)).to_svg()
        assert svg_text.startswith("<svg") and svg_text.endswith("</svg>")
        # 3 kinds x 2 hover states x 4 values, nested in the outer svg
        assert svg_text.count("<svg") == 1 + 3 * 2 * 4

    def test_string_mode_and_repr(self):
        sw = swatches("single")
        assert sw._repr_svg_() == sw.to_svg()

    def test_cell_is_what_stilllife_draws(self):
        mode = Count(aes=INDEXED_3)
        my_aes = aes.Shape(stroke_color="black")
        cell = swatches(mode, aes=my_aes)._cell("shape", 2, hovered=True)
        builder = default_wash.build(_SAMPLES["shape"], mode=mode, aes=my_aes, value={"r": 2})
        assert cell == StillLife(builder, hovered="r").to_svg()

    def test_wash_method_uses_that_wash(self):
        wash = Wash(shape=aes.Shape(fill_color="khaki"))
        assert 'fill="khaki"' in wash.swatches().to_svg()
        assert 'fill="khaki"' not in swatches().to_svg()

    def test_cells_are_placed_without_their_own_size(self):
        svg_text = swatches().to_svg()
        nested = re.findall(r"<svg x=[^>]*>", svg_text)
        assert nested and all(n.count("width=") == 1 for n in nested)

    def test_pointer_on_hovered_samples_only(self):
        from shinymap._swatches import _POINTER

        svg_text = swatches(Cycle(n=4)).to_svg()
        assert svg_text.count(_POINTER) == 3 * 4  # one per hovered cell
        for kind in ("shape", "line", "text"):
            assert f">{kind}</text>" in svg_text  # one heading per kind
