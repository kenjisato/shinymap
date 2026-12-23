"""Tests for Outline layer metadata."""

import pytest

from shinymap.outline import Outline


class TestPluralLayerKeysRejected:
    """Layer keys became singular in 0.3.0; plural keys must not be silently ignored."""

    @pytest.mark.unit
    @pytest.mark.parametrize("key", ["overlays", "underlays", "annotations"])
    def test_metadata_plural_key_raises(self, key):
        with pytest.raises(ValueError, match=f"'{key}'.*'{key[:-1]}'"):
            Outline.from_dict({"a": "M0 0 L1 1", "_metadata": {key: ["a"]}})

    @pytest.mark.unit
    def test_merge_layers_plural_key_raises(self):
        outline = Outline.from_dict({"a": "M0 0 L1 1"})
        with pytest.raises(ValueError, match="'overlays'.*'overlay'"):
            outline.merge_layers({"overlays": ["a"]})

    @pytest.mark.unit
    def test_map_layers_plural_key_raises(self):
        from shinymap import Map

        with pytest.raises(ValueError, match="'underlays'.*'underlay'"):
            Map(layers={"underlays": ["a"]})

    @pytest.mark.unit
    def test_singular_keys_still_work(self):
        outline = Outline.from_dict({"a": "M0 0 L1 1", "_metadata": {"overlay": ["a"]}})
        assert outline.overlay_ids() == ["a"]


class TestGeometryStub:
    @pytest.mark.unit
    def test_import_module_raises(self):
        import importlib
        import sys

        sys.modules.pop("shinymap.geometry", None)
        with pytest.raises(ImportError, match="renamed to 'shinymap.outline'"):
            importlib.import_module("shinymap.geometry")

    @pytest.mark.unit
    def test_from_import_raises(self):
        import sys

        sys.modules.pop("shinymap.geometry", None)
        with pytest.raises(ImportError, match="renamed to 'shinymap.outline'"):
            from shinymap.geometry import Geometry  # noqa: F401


class TestFromSvgDuplicateIds:
    """from_svg must not silently overwrite elements that share an id."""

    @staticmethod
    def _write(tmp_path, body):
        svg = tmp_path / "map.svg"
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">{body}</svg>')
        return svg

    @pytest.mark.unit
    def test_duplicate_path_ids_raise(self, tmp_path):
        svg = self._write(tmp_path, '<path id="A" d="M0 0 L1 1"/><path id="A" d="M2 2 L3 3"/>')
        with pytest.raises(ValueError, match=r"'A'.*map\.svg"):
            Outline.from_svg(svg)

    @pytest.mark.unit
    def test_duplicate_id_across_element_types_raises(self, tmp_path):
        svg = self._write(
            tmp_path, '<path id="A" d="M0 0 L1 1"/><circle id="A" cx="1" cy="1" r="1"/>'
        )
        with pytest.raises(ValueError, match="'A'"):
            Outline.from_svg(svg)

    @pytest.mark.unit
    def test_unique_ids_unchanged(self, tmp_path):
        svg = self._write(
            tmp_path, '<path id="A" d="M0 0 L1 1"/><circle id="B" cx="1" cy="1" r="1"/>'
        )
        assert set(Outline.from_svg(svg).regions) == {"A", "B"}

    @pytest.mark.unit
    def test_auto_ids_skip_explicit_ids(self, tmp_path):
        svg = self._write(
            tmp_path,
            '<path d="M0 0 L1 1"/><path id="path_1" d="M2 2 L3 3"/><path d="M4 4 L5 5"/>',
        )
        assert set(Outline.from_svg(svg).regions) == {"path_1", "path_2", "path_3"}


class TestCredit:
    """Outline.credit(lang): the credit line to publish with a map (#273)."""

    def _outline(self, **metadata):
        return Outline.from_dict({"a": ["M 0 0"]}).update_metadata(metadata)

    def test_returns_the_line_in_that_language(self):
        outline = self._outline(credit={"en": "Made by me", "ja": "自作"})
        assert outline.credit("en") == "Made by me"
        assert outline.credit("ja") == "自作"

    def test_no_credit_means_empty_string(self):
        assert self._outline(source="X", license="Public domain").credit("en") == ""

    def test_missing_language_names_the_ones_present(self):
        outline = self._outline(credit={"ja": "自作"})
        with pytest.raises(ValueError, match=r"no credit in 'en'; it has: 'ja'"):
            outline.credit("en")

    def test_a_single_string_is_the_line_in_every_language(self):
        outline = self._outline(credit="Made with Natural Earth")
        assert outline.credit() == "Made with Natural Earth"
        assert outline.credit("ja") == "Made with Natural Earth"

    def test_per_language_credit_needs_lang(self):
        outline = self._outline(credit={"en": "Made by me", "ja": "自作"})
        with pytest.raises(ValueError, match=r"name one of: 'en', 'ja'"):
            outline.credit()

    def test_survives_json(self, tmp_path):
        path = tmp_path / "map.json"
        self._outline(credit={"en": "Made by me"}).to_json(path)
        assert Outline.from_json(path).credit("en") == "Made by me"
