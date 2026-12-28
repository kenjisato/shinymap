"""StillLife class for static map analysis and export.

Like a still life painting, this class captures a map's state at a
specific moment for aesthetic inspection and static SVG export.

The painting metaphor:
- Wash: Prepare the canvas with default colors (like a watercolor wash)
- Map/MapBuilder: Work in progress, dynamic and changing
- StillLife: Static captured scene, ready for analysis and display
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .aes._core import BaseAesthetic, ByGroup, ByState, IndexedAesthetic
from .relative import AestheticConfig, RegionState, resolve_region
from .types import MISSING, MissingType

if TYPE_CHECKING:
    from ._map import MapBuilder
    from .outline import Outline
    from .uicore._render_map import _MapRenderer
    from .uicore._wash import WashResult


class StillLife:
    """Static snapshot of a map for aesthetic analysis and SVG export.

    Like a still life painting, this class captures a map's state at a
    specific moment, allowing you to:

    - Inspect resolved aesthetics for any region
    - Export a static SVG with specific hover/selection states

    It takes the ``@render_map`` function itself, to draw the map its output
    shows; ``Map(...)``, to draw a map with the default wash or with an
    ``output_map()``'s settings (``map_id=``); or a builder from a wash's
    ``build()``, such as ``default_wash.build()``.

    Given a ``@render_map`` (or ``@<wash>.render_map``) function, StillLife calls
    it and draws the ``Map`` it returns with the settings its ``output_map()``
    gave, as ``@render_map`` does, in Core and in Shiny Express. Called inside a
    render function or a reactive calc, the picture follows the inputs the
    function reads, and ``req()`` stops it as it stops the output. The function
    runs again for every picture: put heavy work in a ``@reactive.calc`` that
    both read.

    Args:
        builder: A ``@render_map`` function, ``Map(...)``, or a MapBuilder from
            ``WashResult.build()``.
        value: Override value dict. If None, uses builder's value.
        hovered: Region ID to show as hovered.
        map_id: ID of an ``output_map()``. The picture then uses that
            output's outline, mode, wash and ``aes``, with the map layered over
            them exactly as ``@render_map`` does, so ``Map()`` needs no outline.
            In a session it uses the ``output_map()`` that this session shows,
            as ``@render_map`` does; outside a session, the latest one created.
        wash: Wash to draw a ``Map(...)`` with, when there is no
            ``output_map()`` to follow. Default: ``shinymap.default_wash``.

    Raises:
        ValueError: If both ``map_id`` and ``wash`` are given, if
            ``map_id`` names no ``output_map()``, if there is no outline,
            or if a ``@render_map`` function or a builder from a wash's
            ``build()`` is combined with either.
        TypeError: If a ``@render_map`` function is ``async def``, or returns
            anything but a ``Map``.

    Examples:
        >>> from shinymap import Wash, StillLife, aes, Outline
        >>> wc = Wash(shape=aes.ByState(
        ...     base=aes.Shape(fill_color="gainsboro"),
        ...     select=aes.Shape(fill_color="royalblue"),
        ... ))
        >>> outline = Outline.from_dict({"a": "M 0 0 L 10 10", "b": "M 20 0 L 30 10"})
        >>> builder = wc.build(outline, value={"a": 1, "b": 0})
        >>> pic = StillLife(builder)
        >>> pic.aes("a")["fill_color"]  # Selected (value=1)
        'royalblue'
        >>> pic.aes("b")["fill_color"]  # Not selected (value=0)
        'gainsboro'

        Pass ``Map(...)`` to draw it with the default wash, or follow an
        ``output_map()`` with ``map_id=``:

        >>> from shinymap import Map, output_map
        >>> outline = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})
        >>> pic = StillLife(Map(outline, fill_color={"a": "red"}))
        >>> pic.aes("a")["fill_color"]
        'red'
        >>> _ = output_map("result", outline)
        >>> pic = StillLife(Map(fill_color={"a": "lime"}), map_id="result")
        >>> pic.aes("a")["fill_color"]
        'lime'

        In an app, pass the ``@render_map`` function to save the map as SVG (Shiny
        Express shown; in Core, ``output_map()`` goes in the UI and the rest in the
        server):

        ```python
        with output_map("result", outline, mode=Display(clickable=True)):

            @render_map
            def result():
                return Map(fill_color={"a": input.color()})


        @render.download_button(filename="map.svg", label="Save as SVG")
        def save():
            yield StillLife(result).to_svg()
        ```
    """

    def __init__(
        self,
        builder: MapBuilder | _MapRenderer,
        *,
        value: dict[str, int] | None = None,
        hovered: str | None = None,
        map_id: str | None = None,
        wash: WashResult | None = None,
    ):
        """Create a still life from a map; the arguments are described above."""
        from .uicore._render_map import _MapRenderer

        from_output: str | None = None  # resolved ID of the @render_map's output
        if isinstance(builder, _MapRenderer):
            if map_id is not None or wash is not None:
                raise ValueError(
                    "A @render_map function draws with its own output's settings; "
                    "drop map_id= and wash=."
                )
            from_output = builder._resolved_output_id()
            builder = _call_render_map(builder)

        if map_id is not None and wash is not None:
            raise ValueError(
                "Pass either map_id= (follow an output_map()) or wash=, not both: "
                "the output already has its wash."
            )

        static: Mapping[str, Any] = {}
        # A render function's Map is drawn as its output draws it, even a build() result
        if builder._resolved_aes is not None and from_output is None:
            if map_id is not None or wash is not None:
                raise ValueError(
                    "This builder comes from Wash.build() and already has its look; "
                    "pass Map(...) to use map_id= or wash=."
                )
            outline = builder._outline
            view_box = builder._view_box
            resolved_aes = builder._resolved_aes
            mode = getattr(builder, "_mode", None)
        else:
            from .uicore._render_map import _resolve_map_aes, _resolve_map_geometry

            if from_output is not None:
                from .uicore._registry import settings_for

                # As @render_map: without recorded settings it draws the Map alone
                static = settings_for(from_output) or {}
            elif map_id is not None:
                from shiny.module import resolve_id

                from .uicore._registry import settings_for

                found = settings_for(resolve_id(map_id))
                if found is None:
                    raise ValueError(
                        f"No output_map({map_id!r}) found. Call output_map() first, "
                        "or pass wash= to draw the map on its own."
                    )
                static = found
            elif wash is not None:
                static = {"wash_config": wash.config}
            else:
                static = {}

            outline, view_box = _resolve_map_geometry(builder, static)
            if outline is None:
                where = (
                    f"or to output_map({from_output!r})"
                    if from_output is not None
                    else "or pass map_id= of an output_map() that has one"
                )
                raise ValueError(
                    f"StillLife needs an outline: pass it to Map(outline, ...), {where}."
                )
            from .uicore._util import _check_map_names

            _check_map_names(
                builder, static, outline, map_id=from_output or map_id, drawn_by="StillLife"
            )
            resolved_aes = _resolve_map_aes(builder._aes, static, outline)
            mode = static.get("mode")

        if outline is None:
            raise ValueError("MapBuilder lacks _outline.")
        if value is not None:
            from .uicore._util import _name_checks, _warn_unknown_names

            _warn_unknown_names(outline, "StillLife", _name_checks(value=value))

        # The legend's regions come after the names were checked (#169)
        from .uicore._render_map import _resolve_map_legend

        legend = _resolve_map_legend(builder, static)
        if legend is not None:
            from ._legend import apply_legend

            outline, view_box, resolved_aes = apply_legend(
                legend, outline, view_box, resolved_aes, mode=mode, scale=builder._legend_scale()
            )

        self._outline: Outline = outline
        self._view_box: Any = view_box
        self._resolved_aes: ByGroup = resolved_aes
        self._value: Mapping[str, int] = value if value is not None else (builder._value or {})
        self._hovered: str | None = hovered
        self._mode: Any = mode
        # As in the JS components, these layers draw the base look only
        self._non_interactive = (
            set(outline.underlay_ids()) | set(outline.overlay_ids()) | set(outline.annotation_ids())
        )

    def _region_group(self, region_id: str) -> str | None:
        for group_name, region_ids in self._outline.groups().items():
            if region_id in region_ids:
                return group_name
        return None

    def _indexed_for(self, region_id: str) -> IndexedAesthetic | None:
        """The indexed aesthetic that applies to a region, as in the JS components.

        ``mode.aes`` is either one ``aes.Indexed`` for every region, or an
        ``aes.ByGroup`` of them keyed by region ID or group name.
        """
        if region_id in self._non_interactive:
            return None
        mode_aes = getattr(self._mode, "aes", None)
        if isinstance(mode_aes, IndexedAesthetic):
            return mode_aes
        if isinstance(mode_aes, ByGroup):
            direct = mode_aes.get(region_id, MISSING)
            if isinstance(direct, IndexedAesthetic):
                return direct
            group = self._region_group(region_id)
            if group is not None:
                by_group = mode_aes.get(group, MISSING)
                if isinstance(by_group, IndexedAesthetic):
                    return by_group
        return None

    def _apply_indexed(
        self, aesthetic: BaseAesthetic, indexed: IndexedAesthetic, count: int
    ) -> BaseAesthetic:
        """Override the properties ``indexed`` defines, picked by ``count``.

        Cycle wraps (``count % n``, then modulo the list length); other modes
        clamp to the last entry. This mirrors ``resolveIndexedAesthetic`` in JS.
        """
        import dataclasses

        n = getattr(self._mode, "n", None)
        wrap = isinstance(n, int) and n > 0
        max_count = getattr(self._mode, "max_count", None)
        if isinstance(max_count, int):
            count = min(count, max_count)  # Count(max_count=k)
        index = count % n if isinstance(n, int) and n > 0 else count

        names = {f.name for f in dataclasses.fields(aesthetic)}
        overrides: dict[str, Any] = {}
        for name in (
            "fill_color",
            "fill_opacity",
            "stroke_color",
            "stroke_width",
            "stroke_dasharray",
        ):
            value = getattr(indexed, name)
            if value is None or name not in names:
                continue
            if isinstance(value, list):
                if not value:
                    continue
                value = value[index % len(value)] if wrap else value[min(index, len(value) - 1)]
            overrides[name] = value
        return dataclasses.replace(aesthetic, **overrides)  # type: ignore[type-var]

    def _lookup_by_state(self, region_id: str) -> ByState:
        """Look up the ByState for a region following the resolution hierarchy.

        Resolution order:
        1. Exact region_id match
        2. Group match (if region belongs to a group)
        3. Element type match (__shape, __line, __text)
        4. Global fallback (__all)

        Args:
            region_id: The region ID to look up

        Returns:
            ByState for the region (may be from higher level in hierarchy)
        """
        # 1. Check for exact region match
        region_entry = self._resolved_aes.get(region_id, MISSING)
        if isinstance(region_entry, ByState):
            return region_entry

        # 2. Check for group match: the first group holding the region that has an
        # entry, as JS looks up (a region in several such groups has its own merged
        # entry from WashConfig.apply, so it never gets here)
        for group_name, region_ids in self._outline.groups().items():
            if region_id in region_ids:
                group_entry = self._resolved_aes.get(group_name, MISSING)
                if isinstance(group_entry, ByState):
                    return group_entry

        # 3. Check for element type match
        region_types = self._outline.region_types()
        elem_type = region_types.get(region_id, "shape")
        type_key = f"__{elem_type}"
        type_entry = self._resolved_aes.get(type_key, MISSING)
        if isinstance(type_entry, ByState):
            return type_entry

        # 4. Fall back to __all
        all_entry = self._resolved_aes.get("__all", MISSING)
        if isinstance(all_entry, ByState):
            return all_entry

        # Should not happen if WashResult.build() was used correctly
        from .aes import _defaults as aes_defaults

        return ByState(base=aes_defaults.shape)

    def _build_aesthetic_config(self, by_state: ByState) -> AestheticConfig:
        """Build AestheticConfig from ByState for resolve_region().

        Args:
            by_state: ByState with base, select, hover aesthetics

        Returns:
            AestheticConfig ready for resolve_region()
        """
        # Extract base, select, hover from ByState
        aes_base = by_state.base if isinstance(by_state.base, BaseAesthetic) else None
        aes_select = by_state.select if isinstance(by_state.select, BaseAesthetic) else None

        # Handle hover: MISSING means use default, None means disabled
        aes_hover: BaseAesthetic | None | MissingType
        if isinstance(by_state.hover, BaseAesthetic):
            aes_hover = by_state.hover
        elif by_state.hover is None:
            aes_hover = None
        else:
            aes_hover = MISSING

        return AestheticConfig(
            aes_base=aes_base,
            aes_select=aes_select,
            aes_hover=aes_hover,
        )

    def aes(
        self,
        region: str,
        *,
        is_hovered: bool | None = None,
    ) -> dict[str, Any]:
        """Get resolved aesthetic for a region.

        Args:
            region: Region ID to get aesthetic for
            is_hovered: Override hover state. If None, uses the hovered
                region set in StillLife constructor.

        Returns:
            Dict of resolved aesthetic properties (fill_color, stroke_width, etc.)

        Examples:
            >>> from shinymap import Wash, StillLife, aes, Outline
            >>> wc = Wash(shape=aes.ByState(
            ...     base=aes.Shape(fill_color="gainsboro", stroke_width=1.0),
            ...     select=aes.Shape(fill_color="royalblue"),
            ... ))
            >>> outline = Outline.from_dict({"a": "M 0 0 L 10 10"})
            >>> builder = wc.build(outline, value={"a": 1})
            >>> pic = StillLife(builder)
            >>> resolved = pic.aes("a")
            >>> resolved["fill_color"]
            'royalblue'
            >>> resolved["stroke_width"]
            1.0
        """
        if is_hovered is None:
            is_hovered = self._hovered == region
        return self._resolve(region, self._value.get(region, 0), is_hovered)

    def _resolve(self, region: str, value: int, hovered: bool) -> dict[str, Any]:
        """Resolved look of a region with the given value and hover state."""
        return self._aesthetic_to_dict(self._resolve_look(region, value, hovered))

    def _resolve_look(self, region: str, value: int, hovered: bool) -> BaseAesthetic:
        """``_resolve`` as an aesthetic (the legend draws a square with it, #124)."""
        # Look up ByState for region
        by_state = self._lookup_by_state(region)

        # Build config
        config = self._build_aesthetic_config(by_state)

        indexed = self._indexed_for(region)
        if indexed is not None:
            # A region an indexed aesthetic applies to shows its state through the
            # base look and draws no select layer: base -> indexed values -> hover,
            # as in the JS components. Other regions show selection as usual (#162).
            base_state = RegionState(region_id=region, value=0, is_hovered=False)
            base: BaseAesthetic = resolve_region(base_state, config)
            base = self._apply_indexed(base, indexed, value)
            if not hovered:
                return base
            hover_config = AestheticConfig(
                aes_base=base, aes_select=None, aes_hover=config.aes_hover
            )
            hover_state = RegionState(region_id=region, value=0, is_hovered=True)
            return resolve_region(hover_state, hover_config)

        # Build state
        state = RegionState(
            region_id=region,
            value=value,
            is_hovered=hovered,
        )

        # TODO: resolve_region() always returns ShapeAesthetic regardless of element type.
        #       This means Line/Text elements get fill_color/fill_opacity which don't apply.
        #       Consider adding element type awareness to return LineAesthetic/TextAesthetic.
        #       See: https://github.com/kenjisato/shinymap/issues/3
        return resolve_region(state, config)

    def _aesthetic_to_dict(self, aes: BaseAesthetic) -> dict[str, Any]:
        """Convert a resolved aesthetic to a dict.

        Args:
            aes: Resolved BaseAesthetic (ShapeAesthetic, LineAesthetic, etc.)

        Returns:
            Dict with all aesthetic properties
        """
        result: dict[str, Any] = {}
        for f in fields(aes):
            value = getattr(aes, f.name)
            if not isinstance(value, MissingType):
                result[f.name] = value
        return result

    def aes_table(
        self,
        *,
        region_ids: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Get resolved aesthetics for multiple regions.

        Args:
            region_ids: Specific region IDs to include. If None, includes
                all regions in the outline.

        Returns:
            List of dicts, each containing region_id and resolved aesthetics.

        Examples:
            >>> from shinymap import Wash, StillLife, aes, Outline
            >>> wc = Wash(shape=aes.Shape(fill_color="gainsboro"))
            >>> outline = Outline.from_dict({"a": "M 0 0", "b": "M 10 0"})
            >>> builder = wc.build(outline, value={"a": 1, "b": 0})
            >>> pic = StillLife(builder)
            >>> table = pic.aes_table()
            >>> len(table)
            2
            >>> table[0]["region_id"] in ["a", "b"]
            True
        """
        # Determine which regions to include
        if region_ids is None:
            region_ids = list(self._outline.regions.keys())

        result: list[dict[str, Any]] = []
        for region_id in region_ids:
            aes_dict = self.aes(region_id)
            aes_dict["region_id"] = region_id
            result.append(aes_dict)

        return result

    def to_svg(
        self,
        output: str | Path | None = None,
        *,
        fit: bool = False,
    ) -> str | None:
        """Generate static SVG with resolved aesthetics.

        Renders layers in order: underlay → base → overlay → selection → hover
        → annotation. Regions with an indexed aesthetic show their state in the
        base layer and get no selection copy, as in the JS components.

        Args:
            output: If provided, write SVG to file and return None.
                If None, return SVG as string.
            fit: If True, the SVG fills its container (``width="100%"``,
                ``height="100%"``) and keeps its aspect ratio, e.g. inside
                ``ui.HTML()`` or a page. If False, its size is the viewBox's, in
                pixels.

        Returns:
            SVG string if output is None, otherwise None.
        """
        import dataclasses

        import svg

        from .svg import Path as PathElement

        # ViewBox
        vb = self._view_box if self._view_box is not None else self._outline.viewbox()
        viewbox_str = vb if isinstance(vb, str) else f"{vb[0]} {vb[1]} {vb[2]} {vb[3]}"

        # Layer sets
        overlays = set(self._outline.overlay_ids())
        underlays = set(self._outline.underlay_ids())
        hidden = set(self._outline.hidden_ids())
        annotations = set(self._outline.annotation_ids())

        # Helper to apply aesthetics to element
        def style_element(elem: Any, aes_dict: dict[str, Any]) -> svg.Element:
            if isinstance(elem, str):
                elem = PathElement(d=elem)  # type: ignore[arg-type]
            kwargs: dict[str, Any] = {}

            # Check if element is a Line (no fill support)
            is_line = hasattr(elem, "element_name") and elem.element_name == "line"

            # Map aes keys to SVG attrs (skip fill for lines)
            # None means "none", as in the browser; a missing fill would be black (#144)
            if not is_line:
                if "fill_color" in aes_dict:
                    kwargs["fill"] = aes_dict["fill_color"] or "none"
                if "fill_opacity" in aes_dict:
                    kwargs["fill_opacity"] = aes_dict["fill_opacity"]
            if "stroke_color" in aes_dict:
                kwargs["stroke"] = aes_dict["stroke_color"] or "none"
            if "stroke_width" in aes_dict:
                kwargs["stroke_width"] = aes_dict["stroke_width"]
            if "stroke_dasharray" in aes_dict:
                kwargs["stroke_dasharray"] = aes_dict["stroke_dasharray"]
            if aes_dict.get("non_scaling_stroke") is True:
                # Stroke width in screen pixels, as the browser draws it (#141)
                kwargs["vector_effect"] = "non-scaling-stroke"

            return dataclasses.replace(elem, **kwargs)  # type: ignore[type-var]

        # Build element list in layer order
        svg_elements: list[svg.Element] = []

        region_types = self._outline.region_types()

        def render(region_id: str, is_hovered: bool = False, overlay: bool = False) -> None:
            # Layers below the selection overlay draw a selected region's base look;
            # its select look is drawn once, by the selection overlay, over that base
            # (as the JS components do). Indexed regions show the value in the base look.
            value = self._value.get(region_id, 0)
            if not overlay and self._indexed_for(region_id) is None:
                value = 0
            aes_dict = self._resolve(region_id, value, is_hovered)
            if region_types.get(region_id) == "line":
                # Line regions (path_as_line) are stroke only, as in the browser
                aes_dict = {**aes_dict, "fill_color": "none"}
            for elem in self._outline.regions.get(region_id, []):
                svg_elements.append(style_element(elem, aes_dict))  # type: ignore[arg-type]

        # Render layers: underlay → base → overlay → selection → hover
        for region_id in self._outline.regions:
            if region_id in hidden:
                continue
            if region_id in underlays:
                render(region_id)

        for region_id in self._outline.regions:
            if region_id in hidden | underlays | overlays | annotations:
                continue
            render(region_id)

        for region_id in self._outline.regions:
            if region_id in overlays:
                render(region_id)

        # Selection overlay: only regions that have a select look and no indexed
        # aesthetic, as in the JS components (lines have no select look by default)
        for region_id in self._outline.regions:
            if (
                region_id not in hidden | underlays | overlays | annotations
                and self._value.get(region_id, 0) > 0
                and self._indexed_for(region_id) is None
                and isinstance(self._lookup_by_state(region_id).select, BaseAesthetic)
            ):
                render(region_id, overlay=True)

        # Hover overlay, unless hover is switched off (None), as in the JS components
        if (
            self._hovered
            and self._hovered not in hidden
            and self._lookup_by_state(self._hovered).hover is not None
        ):
            render(self._hovered, is_hovered=True, overlay=True)

        # Annotation: always on top, even above hover
        for region_id in self._outline.regions:
            if region_id in annotations and region_id not in hidden:
                render(region_id)

        # Create SVG
        root = svg.SVG(
            width="100%" if fit else str(vb[2]),  # type: ignore[arg-type]
            height="100%" if fit else str(vb[3]),  # type: ignore[arg-type]
            viewBox=viewbox_str,  # type: ignore[arg-type]
            elements=svg_elements,
        )
        svg_str = str(root)

        if output is not None:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            Path(output).write_text(svg_str, encoding="utf-8")
            return None
        return svg_str


__all__ = ["StillLife"]


def _call_render_map(renderer: _MapRenderer) -> MapBuilder:
    """Run a ``@render_map`` function for ``StillLife`` and return its ``Map``."""
    from ._map import MapBuilder

    name = renderer.output_id
    if renderer.fn.is_async():
        raise TypeError(
            f"StillLife cannot run `async def {name}()`; "
            "make the @render_map function a plain `def`."
        )
    value = renderer.fn.get_sync_fn()()
    if not isinstance(value, MapBuilder):
        raise TypeError(
            f"StillLife needs a Map from @render_map `{name}()`, got {type(value).__name__}."
        )
    return value
