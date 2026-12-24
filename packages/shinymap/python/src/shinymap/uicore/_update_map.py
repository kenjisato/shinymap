"""Update map function for Shiny.

This module provides the update_map function for updating
map components without full re-render.
"""

from collections.abc import Mapping
from typing import Any

from shiny import reactive
from shiny.module import resolve_id
from shiny.session import Session, require_active_session
from shiny.types import SilentException

from .._legend import apply_legend
from ..aes._core import BaseAesthetic, ByGroup, ByState, ShapeAesthetic
from ..payload import build_aes_payload
from ..types import CountMap, TooltipMap
from ._registry import Settings, settings_for
from ._util import _name_checks, _warn_unknown_names
from ._wash import layer_user_aes

# Type alias for aes parameter
AesType = ByGroup | ByState | BaseAesthetic | None


def update_map(
    id: str,
    *,
    aes: AesType = None,
    fill_color: Mapping[str, str] | None = None,
    value: CountMap = None,
    tooltips: TooltipMap = None,
    session: Session | None = None,
) -> None:
    """Change an input_map from the server, keeping the user's selection.

    Use it to set the selection (for example, to clear it with a button), or to
    repaint the map as data changes while the user keeps choosing. To change an
    ``output_map``, return a new ``Map`` from its ``@render_map``.

    Each update that gives ``aes`` or ``fill_color`` is layered over the map's own
    ``input_map(aes=...)`` and its wash, as ``Map(aes=...)`` is over
    ``output_map(aes=...)``. It replaces the look of the previous update: to keep
    a color, give it again. An update that gives neither keeps the current look.

    Args:
        id: The map element ID.
        aes: The look, as in ``input_map(aes=)``.
        fill_color: A color per region ID, as in ``Map(fill_color=)``; layered
            over ``aes``.
        value: Selection state of an ``input_map``, as in ``input_map(value=)``;
            ``{}`` clears it. Without it, the user's selection stays.
        tooltips: Region tooltips. They replace the map's tooltips.
        session: A Session instance. If not provided, it is inferred via
            get_current_session().

    Raises:
        ValueError: ``aes`` or ``fill_color`` is given for an ``output_map``, or
            for an ID no ``input_map`` has.

    Names the map does not have give a warning; the map ignores them.

    Examples:
        ```python
        from shinymap import update_map

        @reactive.effect
        @reactive.event(input.clear)
        def _():
            update_map("my_map", value={})  # clear the selection

        @reactive.effect
        def _():
            # Repaint each region; the user's selection stays
            update_map("my_map", fill_color=colors[input.tone()])
        ```
    """
    session = require_active_session(session)
    resolved = resolve_id(id)
    where = f'update_map("{id}")'

    updates: dict[str, Any] = {}
    settings = _settings(resolved)
    if settings is not None and settings.get("kind") == "input":
        _warn_unknown_names(
            settings["outline"],
            where,
            _name_checks(
                value=value,
                tooltips=tooltips,
                fill_color=fill_color,
                aes=aes,
                arg=lambda s: f"update_map({s})",
            ),
        )

    if aes is not None or fill_color is not None:
        if settings is None:
            raise ValueError(f"{where}: there is no input_map with this ID.")
        if settings.get("kind") != "input":
            raise ValueError(
                f"{where}: aes= and fill_color= change an input_map. To repaint an "
                "output_map, return Map(aes=...) or Map(fill_color=...) from its @render_map."
            )
        updates["aes"] = _resolve_aes(settings, aes, fill_color)
    if value is not None:
        updates["value"] = value
    if tooltips is not None:
        updates["tooltips"] = tooltips

    if not updates:
        return  # Nothing to update

    # Send custom message to JavaScript (JS handles snake_case to camelCase)
    msg = {"id": resolved, "updates": updates}
    session._send_message_sync({"custom": {"shinymap-update": msg}})


def _settings(resolved_id: str) -> Settings | None:
    """The map's recorded settings; None if there are none or they are not readable yet."""
    try:
        with reactive.isolate():
            return settings_for(resolved_id)
    except SilentException:
        # The page has not sent the key of its settings yet
        return None


def _resolve_aes(settings: Settings, aes: AesType, fill_color: Mapping[str, str] | None) -> Any:
    """The full aes payload: the update layered over input_map(aes=), through its wash."""
    upper = aes
    if fill_color is not None:
        fills = ByGroup(**{rid: ShapeAesthetic(fill_color=c) for rid, c in fill_color.items()})
        upper = layer_user_aes(aes, fills)
    combined = layer_user_aes(settings.get("user_aes"), upper)
    outline = settings["outline"]
    resolved_aes = settings["wash_config"].apply(combined, outline)

    # The legend's squares take their look from the map's aes
    legend = settings.get("legend")
    if legend is not None:
        view_box = settings.get("view_box") or outline.viewbox()
        outline, _, resolved_aes = apply_legend(
            legend, outline, view_box, resolved_aes, mode=settings["mode"]
        )
    return build_aes_payload(resolved_aes, outline)
