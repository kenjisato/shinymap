"""Output map component for Shiny.

This module provides the internal _output_map function that creates
output map containers.
"""

from collections.abc import MutableMapping
from typing import Any

from htmltools import TagList, css, div, span
from shiny.module import resolve_id

from ..aes._core import ByGroup
from ..mode import Display
from ..outline._core import Outline
from ..types import TooltipMap
from ._registry import key_input_id, record
from ._util import (
    _class_names,
    _dependency,
    _merge_styles,
    _strip_none,
)


def _output_map(
    id: str,
    outline: Outline | None,
    mode: Display,
    resolved_aes: ByGroup,
    tooltips: TooltipMap,
    view_box: tuple[float, float, float, float] | None,
    layers: dict[str, list[str]] | None,
    width: str | None,
    height: str | None,
    class_: str | None,
    style: MutableMapping[str, str] | None,
    wash_config: Any = None,
    user_aes: Any = None,
    legend: Any = None,
) -> TagList:
    """Create an output map container.

    This is the internal base function. Use Wash().output_map() or the
    public output_map() for the full API.

    Args:
        id: Output ID for Shiny.
        outline: Outline object with regions (can be None if provided via @render_map).
        mode: Display mode (hover only, no click).
        resolved_aes: Pre-resolved ByGroup aesthetic (from WashConfig.apply).
        tooltips: Region tooltips as {region_id: tooltip_text}.
        view_box: Override viewBox tuple (x, y, width, height).
        layers: Layer configuration dict with keys: underlay, overlay, hidden.
        width: Container width (CSS).
        height: Container height (CSS).
        class_: Additional CSS classes.
        style: Additional inline styles.
        wash_config: WashConfig that resolved ``resolved_aes``.
        user_aes: The unresolved aes given to output_map(). @render_map layers
            Map(aes=...) over it and resolves the result with ``wash_config``.
        legend: The ``Legend`` each @render_map draw shows, from that draw's
            ``fill_color``, unless ``Map(legend=...)`` replaces it.

    Returns:
        TagList with the output container.
    """
    static_params: dict[str, Any] = {}

    # Resolve ID for module namespacing (used as registry key and container ID)
    resolved = resolve_id(id)

    # Get click input ID if clickable and resolve for module namespacing
    click_input_id = mode.get_click_input_id(id)
    if click_input_id:
        click_input_id = resolve_id(click_input_id)

    if outline is not None:
        # Merge layers into outline metadata
        outline = outline.merge_layers(layers)

        # Store static params as objects (dict conversion happens in @render_map)
        static_params = _strip_none(
            {
                "outline": outline,
                "tooltips": tooltips,
                "view_box": view_box,
                "mode": mode,
                "resolved_aes": resolved_aes,
                "click_input_id": click_input_id,
                "wash_config": wash_config,
                "user_aes": user_aes,
                "layers": layers,
                "legend": legend,
            }
        )
    else:
        # No outline yet (it comes from @render_map): still record the mode, the
        # click input and the wash, or clicks and indexed aes would be lost
        static_params = _strip_none(
            {
                "tooltips": tooltips,
                "view_box": view_box,
                "mode": mode,
                "click_input_id": click_input_id,
                "wash_config": wash_config,
                "user_aes": user_aes,
                "layers": layers,
                "legend": legend,
            }
        )

    # Recorded for this session, or for this page under a key the page sends back (#71)
    key = record(resolved, static_params)
    page_key = (
        span(
            class_="shinymap-page-key",
            hidden="",
            data_shinymap_key_input=key_input_id(resolved),
            data_shinymap_key=key,
        )
        if key is not None
        else None
    )

    # The output element is also the React root: @render_map's output binding
    # draws each new Map into it in place (#245)
    return TagList(
        _dependency(),
        div(
            div(id=resolved, class_="shinymap-output", style="width: 100%; height: 100%;"),
            page_key,
            id=f"shinymap-container-{resolved}",
            class_=_class_names("shinymap-output-container", class_),
            style=css(**_merge_styles(width, height, style)),
        ),
    )
