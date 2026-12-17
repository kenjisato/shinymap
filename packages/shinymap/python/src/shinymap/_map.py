"""Map data model for shinymap.

This module provides the core Map/MapBuilder classes for constructing
map payloads that can be rendered by UI components.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from .aes._core import BaseAesthetic, ByGroup, ByState
from .types import CountMap, TooltipMap
from .uicore._util import _validate_value

if TYPE_CHECKING:
    from ._legend import Legend
    from .aes.color.scale import _Scale
    from .outline import Outline
    from .uicore._wash import WashConfig

# Type alias for resolved aesthetics stored in MapBuilder
ResolvedAesType = ByGroup | None

# Type aliases
AesType = ByGroup | ByState | BaseAesthetic | None


def _viewbox_to_str(view_box: tuple[float, float, float, float] | str | None) -> str | None:
    """Convert viewBox tuple to string format, or pass through string."""
    if view_box is None:
        return None
    if isinstance(view_box, str):
        return view_box
    return f"{view_box[0]} {view_box[1]} {view_box[2]} {view_box[3]}"


class MapBuilder:
    """Fluent builder for constructing map payloads with method chaining.

    Parameters can be provided here or via output_map(). When both are provided,
    builder parameters take precedence.

    Example (traditional):
        @render_map
        def my_map():
            return (
                Map(outline, tooltips=tooltips, view_box=viewbox)
                .with_value(my_counts)
            )

    Example (with static params in output_map()):
        # UI layer
        output_map("my_map", outline, tooltips=TOOLTIPS, view_box=VIEWBOX)

        # Server layer
        @render_map
        def my_map():
            return Map().with_value(my_counts)
    """

    def __init__(
        self,
        regions: Mapping[str, Any] | None = None,
        *,
        tooltips: TooltipMap = None,
        view_box: tuple[float, float, float, float] | None = None,
        _outline: Outline | None = None,
        _resolved_aes: ResolvedAesType = None,
        _mode: Any = None,
    ):
        """Internal constructor - use Map() function instead.

        Args:
            regions: Dict of main regions {regionId: [element1, ...]}
            tooltips: Optional region tooltips
            view_box: ViewBox as tuple (x, y, width, height)
            _outline: (Private) Full Outline object for StillLife analysis
            _resolved_aes: (Private) Pre-resolved ByGroup aesthetics from Wash
            _mode: (Private) Mode object, so StillLife can render indexed aesthetics
        """
        self._regions: Mapping[str, Any] | None = regions
        self._tooltips = tooltips
        self._value: CountMap = None
        self._view_box = view_box
        self._aes: AesType = None
        self._layers: Mapping[str, list[str] | None] | None = None
        # Region IDs given to fill_color=, kept to check them by name (#169)
        self._fill_color: dict[str, str] | None = None
        self._legend: Legend | None = None
        # The scale the fill_color= colors came from, for Legend() (#124)
        self._scale: _Scale | None = None
        self._two_scales = False  # fill_color= got colors from two different scales
        # Private fields for StillLife static analysis
        self._outline: Outline | None = _outline
        self._resolved_aes: ResolvedAesType = _resolved_aes
        self._mode: Any = _mode
        # The wash of a Wash.build() builder, which resolved _resolved_aes (#236)
        self._wash_config: WashConfig | None = None

    def with_tooltips(self, tooltips: TooltipMap) -> MapBuilder:
        """Set region tooltips."""
        self._tooltips = tooltips
        return self

    def with_value(self, value: CountMap) -> MapBuilder:
        """Set region values (counts, selection state).

        Values determine both visual state and selection:
        - value = 0: not selected (base aesthetic)
        - value > 0: selected (select aesthetic applied)

        Integer-like values (e.g. numpy ints from pandas) are converted to ``int``.
        """
        self._value = _validate_value(value, "value")
        return self

    def with_view_box(self, view_box: tuple[float, float, float, float]) -> MapBuilder:
        """Set the SVG viewBox as tuple (x, y, width, height)."""
        self._view_box = view_box
        return self

    def with_aes(self, aes: AesType) -> MapBuilder:
        """Set aesthetic configuration.

        Args:
            aes: Aesthetic config (ByGroup, ByState, or BaseAesthetic)
        """
        self._set_aes(aes)
        return self

    def with_fill_color(self, fill_color: Mapping[str, str]) -> MapBuilder:
        """Color regions by ID, e.g. with the output of ``aes.color.scale_sequential``.

        Each entry becomes ``aes.Shape(fill_color=...)`` for that region, layered
        over any aes already set: other properties of the region are kept.
        Colors from a ``scale_*`` function also give ``Legend()`` its scale.

        Args:
            fill_color: Mapping of region ID to color.

        Examples:
            ```pycon
            @render_map
            def my_map():
                colors = scale_sequential(counts, region_ids, max_count=5)
                return Map().with_value(counts).with_fill_color(colors)

            ```
        """
        from .aes._core import ByGroup, ShapeAesthetic
        from .aes.color.scale import _ScaleColors
        from .uicore._wash import layer_user_aes

        if isinstance(fill_color, _ScaleColors):
            new = fill_color.scale
            if self._scale is None:
                self._scale = new
            elif self._scale == new:
                # One scale over parts of the map: "no data" if any part has it
                used = self._scale.neutral_used or new.neutral_used
                self._scale = dataclasses.replace(self._scale, neutral_used=used)
            else:
                self._two_scales = True  # fine, unless a legend has to pick one
        self._fill_color = {**(self._fill_color or {}), **fill_color}
        fills = ByGroup(**{rid: ShapeAesthetic(fill_color=c) for rid, c in fill_color.items()})
        self._set_aes(layer_user_aes(self._aes, fills))
        return self

    def _set_aes(self, aes: AesType) -> None:
        """Set the aes; a ``Wash.build()`` builder resolves it again through its wash.

        ``StillLife`` draws such a builder from its resolved aes, so aes layered
        after ``Wash.build()`` must reach it (#236).
        """
        self._aes = aes
        if self._wash_config is not None and self._outline is not None:
            self._resolved_aes = self._wash_config.apply(aes, self._outline)

    def _legend_scale(self) -> _Scale | None:
        """The scale a legend shows; ValueError if fill_color= had two."""
        if self._two_scales:
            raise ValueError(
                "The legend cannot tell which scale to show: fill_color= got colors from "
                "two different scale_* calls. Color the map with one scale_* call over all "
                "its regions, or draw it without legend=."
            )
        return self._scale

    def with_legend(self, legend: Legend) -> MapBuilder:
        """Draw a legend beside the map (see ``Legend``).

        Replaces the legend given to ``output_map(legend=...)``.
        """
        self._legend = legend
        return self

    def with_layers(self, layers: Mapping[str, list[str] | None]) -> MapBuilder:
        """Set layer configuration.

        Args:
            layers: Region or group IDs per layer, with keys 'underlay', 'overlay',
                'annotation', 'hidden'
        """
        from .outline._outline import reject_plural_layer_keys

        reject_plural_layer_keys(layers, "layers=")
        self._layers = layers
        return self


def Map(
    outline: Outline | None = None,
    *,
    view_box: tuple[float, float, float, float] | None = None,
    tooltips: dict[str, str] | None = None,
    value: dict[str, int] | None = None,
    aes: AesType = None,
    fill_color: Mapping[str, str] | None = None,
    layers: Mapping[str, list[str] | None] | None = None,
    legend: Legend | None = None,
) -> MapBuilder:
    """Create map from Outline object.

    When used with output_map() that provides static outline, you can call Map()
    without arguments. Otherwise, provide an Outline object.

    Args:
        outline: Outline object with regions, viewBox, metadata.
            Optional when used with output_map()
        view_box: Override viewBox tuple (for zoom/pan).
            If None, uses outline.viewbox()
        tooltips: Region tooltips
        value: Region values (counts, selection state).
            Values determine both visual state and selection:
            - value = 0: not selected (base aesthetic)
            - value > 0: selected (select aesthetic applied)
        aes: Aesthetic configuration (ByGroup, ByState, or BaseAesthetic).
            ByState and single aesthetics apply to every region.
        fill_color: Mapping of region ID to fill color, e.g. from
            ``aes.color.scale_sequential``. Layered over ``aes``.
        layers: Region or group IDs per layer (keys: underlay, overlay, annotation,
            hidden)
        legend: A ``Legend`` drawn beside the map, showing the scale of the
            ``fill_color`` colors. Replaces ``output_map(legend=...)``.

    Examples:
        ```pycon
        # Standalone usage
        geo = Outline.from_dict(data)
        Map(geo, value={"a": 1, "b": 1, "c": 0})

        # With output_map() providing static outline
        output_map("my_map", OUTLINE, tooltips=TOOLTIPS)
        @render_map
        def my_map():
            return Map().with_value(counts)

        # Coloring by value
        @render_map
        def my_map():
            return Map(fill_color=scale_continuous(rates, region_ids, vmin=0, vmax=100))

        ```
    Returns:
        MapBuilder instance for method chaining
    """
    # Validate value (must be non-negative integers)
    value = _validate_value(value, "value")

    if outline is None:
        # No outline provided - will be merged from output_map() static params
        builder = MapBuilder(
            None,  # Will be filled by _apply_static_params
            view_box=view_box,
            tooltips=tooltips,
        )
    else:
        # Extract regions using Outline methods
        main_regions = outline.main_regions()

        # Create MapBuilder with extracted data
        # Pass _outline for aes group expansion in _build_payload
        builder = MapBuilder(
            main_regions,
            view_box=view_box or outline.viewbox(),
            tooltips=tooltips,
            _outline=outline,
        )

    # Apply optional parameters
    if value is not None:
        builder = builder.with_value(value)
    if aes is not None:
        builder = builder.with_aes(aes)
    if fill_color is not None:
        builder = builder.with_fill_color(fill_color)
    if layers is not None:
        builder = builder.with_layers(layers)
    if legend is not None:
        builder = builder.with_legend(legend)

    return builder
