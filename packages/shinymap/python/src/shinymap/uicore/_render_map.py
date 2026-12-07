"""Render map decorator for Shiny.

This module provides the @render_map decorator for creating reactive
map outputs.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from htmltools import Tag, TagList, div
from shiny import render
from shiny.module import resolve_id

from ..payload import build_aes_payload
from ..types import MapBuilder
from ._registry import _static_map_params
from ._util import _normalize_outline
from ._wash import layer_user_aes

if TYPE_CHECKING:
    from ._wash import WashResult


def _resolve_map_aes(builder_aes: Any, static_params: Mapping[str, Any], outline: Any) -> Any:
    """Resolve ``Map(aes=...)`` as ``@render_map`` shows it.

    ``Map(aes=...)`` is layered over ``output_map(aes=...)`` and the result is
    resolved once through the output's wash (the default wash without one), so
    user entries always outrank the wash's defaults. Shared with ``StillLife`` so
    a static picture matches the rendered map.
    """
    if builder_aes is None and static_params.get("resolved_aes") is not None:
        return static_params["resolved_aes"]
    combined = layer_user_aes(static_params.get("user_aes"), builder_aes)
    wash_config = static_params.get("wash_config")
    if wash_config is None:
        from ..ui._ui import default_wash

        wash_config = default_wash.config
    return wash_config.apply(combined, outline)


def _resolve_map_geometry(builder: MapBuilder, static_params: Mapping[str, Any]) -> tuple[Any, Any]:
    """The outline (with its layers) and viewBox ``@render_map`` draws.

    The outline is the one given to ``Map()``, else ``output_map()``'s (builder
    parameters take precedence, as for tooltips and the viewBox). Layers are
    merged key by key: the outline's own, then ``output_map(layers=...)``, then
    ``Map(layers=...)``. The viewBox is ``Map()``'s, else ``output_map()``'s, else
    the outline's.
    Shared with ``StillLife`` so a static picture matches the rendered map.
    """
    outline = builder._outline or static_params.get("outline")
    if outline is not None:
        if builder._outline is not None:
            # output_map()'s own outline already has its layers merged in
            outline = outline.merge_layers(static_params.get("layers"))
        if builder._layers is not None:
            layers = {k: v for k, v in builder._layers.items() if v is not None}
            outline = outline.merge_layers(layers)
    view_box = builder._view_box if builder._view_box is not None else static_params.get("view_box")
    if view_box is None and outline is not None:
        view_box = outline.viewbox()
    return outline, view_box


def _build_payload(
    builder: MapBuilder,
    static_params: dict[str, Any],
) -> dict[str, Any]:
    """Build the final payload dict for JavaScript.

    Handles merging of builder params with static params from output_map(),
    and converts all objects to dicts.
    """
    outline, view_box = _resolve_map_geometry(builder, static_params)

    # Format view_box as string
    vb_str = None
    if view_box is not None:
        if isinstance(view_box, str):
            vb_str = view_box
        else:
            vb_str = f"{view_box[0]} {view_box[1]} {view_box[2]} {view_box[3]}"

    # All regions of the outline: layers say which are overlay, underlay, etc.
    # (Map(outline) keeps only main regions in _regions, so overlays went missing)
    # A MapBuilder made from raw regions (no outline) keeps its own regions.
    regions: Any = None
    if builder._outline is None and builder._regions is not None:
        regions = builder._regions
    elif outline is not None:
        regions = outline.regions

    # Merge aes (see _resolve_map_aes); without an outline it cannot be resolved yet
    merged_aes: Any = None
    if outline is not None:
        merged_aes = _resolve_map_aes(builder._aes, static_params, outline)
    elif builder._aes is not None:
        merged_aes = layer_user_aes(static_params.get("user_aes"), builder._aes)

    # Build aes payload dict
    aes_dict = None
    if merged_aes is not None and outline is not None:
        aes_dict = build_aes_payload(merged_aes, outline)
    elif merged_aes is not None:
        # No outline, use to_js_dict or to_dict
        if hasattr(merged_aes, "to_js_dict"):
            aes_dict = merged_aes.to_js_dict()
        elif hasattr(merged_aes, "to_dict"):
            aes_dict = merged_aes.to_dict()
        else:
            aes_dict = merged_aes

    layers = outline.layers_dict() if outline is not None else builder._layers

    # Get outline metadata
    outline_metadata = None
    if outline is not None:
        outline_metadata = outline.metadata_dict(
            view_box if not isinstance(view_box, str) else None
        )

    # Build payload
    payload: dict[str, Any] = {}

    if regions is not None:
        payload["regions"] = _normalize_outline(regions)
        # JS objects put integer-like keys first; the list keeps the outline's order
        payload["region_order"] = list(regions)
    if builder._tooltips is not None:
        payload["tooltips"] = builder._tooltips
    elif static_params.get("tooltips") is not None:
        payload["tooltips"] = static_params["tooltips"]
    if builder._value is not None:
        payload["value"] = builder._value
    if vb_str is not None:
        payload["view_box"] = vb_str
    if aes_dict is not None:
        payload["aes"] = aes_dict
    if layers is not None:
        payload["layers"] = layers
    if outline_metadata is not None:
        payload["outline_metadata"] = outline_metadata

    return payload


def _render_map_ui(
    payload_dict: dict[str, Any],
    click_input_id: str | None = None,
) -> Tag:
    """Internal: Render a payload dict to HTML.

    Used by @render_map decorator. This creates the inner content
    that goes inside the output_map container.

    Args:
        payload_dict: The payload dict to send to JavaScript
        click_input_id: Optional input ID for click events (from Display(clickable=True))

    Returns:
        Tag with map payload data attribute
    """
    # Build attributes dict
    attrs: dict[str, str] = {
        "class_": "shinymap-output",
        "data_shinymap_output": "1",
        "data_shinymap_payload": json.dumps(payload_dict),
        "style": "width: 100%; height: 100%;",
    }

    # Add click input ID if provided
    if click_input_id:
        attrs["data_shinymap_click_input_id"] = click_input_id

    return div(**attrs)


class RenderMap(render.ui):
    """The Shiny render function for a map output; ``render_map`` makes one.

    In Shiny Express a render function places its own output: this one places
    ``output_map(<id>)`` of its wash. Inside ``with output_map(...):`` the block
    places the output instead and hands its settings to the render function.
    """

    def __init__(self, _fn: Any = None, *, wash: WashResult) -> None:
        self._wash = wash
        # Set by `with output_map(...)` (OutputMapTags.__exit__): the settings of
        # the enclosing output in this run of the app file (each session's own)
        self._block_settings: Mapping[str, Any] | None = None
        super().__init__(_fn)

    def auto_output_ui(self, **kwargs: Any) -> TagList:  # type: ignore[override]
        # Express calls this once, when it builds the page at startup;
        # `@express.output_args(...)` keywords arrive here
        return self._wash.output_map(self.output_id, **kwargs)

    def _settings(self) -> Mapping[str, Any]:
        """The output settings this map is drawn with.

        Those its ``with output_map(...)`` block gave it; else the ``output_map()``
        with its ID (Core, ``ui.hold()``, and a bare ``@render_map`` in Express,
        whose only writer is ``auto_output_ui()`` at startup); else its wash.
        """
        if self._block_settings is not None:
            return self._block_settings
        registered = _static_map_params.get(resolve_id(self.output_id))
        if registered is not None:
            return registered
        return {"wash_config": self._wash.config}

    async def transform(self, value: Any) -> Any:
        from .._map import MapBuilder
        from ..mode import Display

        # Pass through raw Tag/TagList
        if isinstance(value, (Tag, TagList)):
            return await super().transform(value)
        if not isinstance(value, MapBuilder):
            raise TypeError(f"Expected MapBuilder, got {type(value)}")

        static_params = dict(self._settings())
        payload_dict = _build_payload(value, static_params)
        # Default to Display() when output_map() recorded no mode
        mode = static_params.get("mode") or Display()
        payload_dict["mode"] = mode.to_dict()
        tag = _render_map_ui(payload_dict, static_params.get("click_input_id"))
        return await super().transform(tag)
