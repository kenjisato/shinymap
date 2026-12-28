"""Update map function for Shiny.

This module provides the update_map function for updating
map components without full re-render.
"""

from collections.abc import Mapping
from typing import Any

from shiny import reactive
from shiny.module import resolve_id
from shiny.session import Session, require_active_session
from shiny.types import SafeException, SilentException

from .._legend import apply_legend
from ..aes._core import BaseAesthetic, ByGroup, ByState, ShapeAesthetic
from ..mode import initial_value_from_mode
from ..outline._core import Outline
from ..payload import build_aes_payload
from ..types import CountMap, TooltipMap
from . import _registry
from ._registry import Settings, settings_for
from ._util import _Caller, _name_checks, _normalize_outline, _warn_unknown_names
from ._wash import layer_user_aes

# Type alias for aes parameter
AesType = ByGroup | ByState | BaseAesthetic | None


def update_map(
    id: str,
    *,
    outline: Outline | None = None,
    aes: AesType = None,
    fill_color: Mapping[str, str] | None = None,
    value: CountMap = None,
    tooltips: TooltipMap = None,
    session: Session | None = None,
) -> None:
    """Change an input_map from the server: its regions, its look, its selection.

    An input_map's outline and look, with its tooltips, say what each region is,
    as an input's label and choices do. ``update_map`` changes them, as
    ``ui.update_select(label=, choices=)`` does, and sets or keeps the selection.
    To change an ``output_map``, return a new ``Map`` from its ``@render_map``.

    Each update that gives ``outline``, ``aes`` or ``fill_color`` draws the map from
    its own ``input_map(aes=...)`` and wash with the update layered over them, as
    ``Map(aes=...)`` is over ``output_map(aes=...)``. It replaces the look of the
    previous update: to keep a color, give it again. An update that gives none of
    them keeps the current look.

    A new ``outline`` stays until the next one, so a later ``aes`` or ``fill_color``
    names the new regions. It also starts the map's other labels and selection over:

    - Without ``tooltips``, the map shows ``input_map(tooltips=...)``.
    - Without ``value``, the selection is the mode's initial one; the user's
      selection named the old regions.
    - The map takes the new outline's viewBox and layers, and lays out its legend
      again.

    Names the map does not have give a warning and are ignored, so a user's choice
    never stops the app. To try every outline and look an app can switch among,
    call ``Outline.check`` in a test.

    The update is sent once the session's outputs are, so it reaches a map that
    ``@render.ui`` builds in the same cycle. Before any ``input_map`` with this ID
    exists, ``outline``, ``aes`` and ``fill_color`` give a warning and are ignored.

    Args:
        id: The map element ID.
        outline: New regions for the map.
        aes: The look, as in ``input_map(aes=)``.
        fill_color: A color per region ID, as in ``Map(fill_color=)``; layered
            over ``aes``.
        value: Selection state of an ``input_map``, as in ``input_map(value=)``;
            ``{}`` clears it. Without it, the user's selection stays, unless
            ``outline`` is given.
        tooltips: Region tooltips. They replace the map's tooltips.
        session: A Session instance. If not provided, it is inferred via
            get_current_session().

    Raises:
        ValueError: ``outline``, ``aes`` or ``fill_color`` is given for an
            ``output_map``.
        TypeError: ``aes`` is not an aes object.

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

        @reactive.effect
        def _():
            # Other regions: the selection starts over
            update_map("my_map", outline=outlines[input.which()])
        ```
    """
    session = require_active_session(session)
    resolved = resolve_id(id)
    where = f'update_map("{id}")'
    look = outline is not None or aes is not None or fill_color is not None
    if aes is not None and not isinstance(aes, (ByGroup, ByState, BaseAesthetic)):
        raise TypeError(f"{where}: aes= takes an aes object, not {type(aes).__name__}.")
    if look:
        _check_is_input(_settings(resolved, session, look), where)

    # Warnings come after the flush, when app code is no longer on the stack
    caller = _Caller()

    def send() -> None:
        # After the flush, so a map rebuilt in the same cycle (@render.ui) is recorded
        # and in the page before the update reaches it
        _send(session, resolved, where, caller, outline, aes, fill_color, value, tooltips)

    session.on_flushed(send, once=True)


def _send(
    session: Session,
    resolved: str,
    where: str,
    caller: _Caller,
    outline: Outline | None,
    aes: AesType,
    fill_color: Mapping[str, str] | None,
    value: CountMap,
    tooltips: TooltipMap,
) -> None:
    look = outline is not None or aes is not None or fill_color is not None
    settings = _settings(resolved, session, look)
    is_input = settings is not None and settings.get("kind") == "input"
    if look:
        _check_is_input(settings, where)
        if settings is None:
            caller.warn(
                f"{where}: there is no input_map with this ID yet. The update of "
                "outline=, aes= and fill_color= is ignored."
            )
            outline = aes = fill_color = None

    updates: dict[str, Any] = {}
    changes: dict[str, Any] = {}
    if is_input:
        assert settings is not None
        checks = _name_checks(
            value=value,
            tooltips=tooltips,
            fill_color=fill_color,
            aes=aes,
            arg=lambda s: f"update_map({s})",
        )
        if outline is not None:
            changes = {"outline": outline, "view_box": None}
            settings = {**settings, **changes}
            checks += _own_names(settings, tooltips is None)
            # Start over from what input_map() was given; the old labels and the
            # selection named the old regions
            if tooltips is None:
                tooltips = settings.get("tooltips") or {}
            if value is None:
                value = initial_value_from_mode(settings["mode"]) or {}
        _warn_unknown_names(settings["outline"], where, checks, caller=caller)
        if value is not None:
            # The warning above says the map ignores them
            regions = settings["outline"].regions
            value = {k: v for k, v in value.items() if k in regions}
        if outline is not None:
            updates.update(_draw(settings, aes, fill_color))
        elif aes is not None or fill_color is not None:
            updates["aes"] = _draw(settings, aes, fill_color)["aes"]

    if value is not None:
        updates["value"] = value
    if tooltips is not None:
        updates["tooltips"] = tooltips

    if not updates:
        return  # Nothing to update

    # Send custom message to JavaScript (JS handles snake_case to camelCase)
    msg = {"id": resolved, "updates": updates}
    session._send_message_sync({"custom": {"shinymap-update": msg}})
    if changes:
        # Only once the update has been drawn and sent
        _registry.update(session, resolved, changes)


def _check_is_input(settings: Settings | None, where: str) -> None:
    if settings is not None and settings.get("kind") != "input":
        raise ValueError(
            f"{where}: outline=, aes= and fill_color= change an input_map. To change "
            "an output_map, return Map(outline, aes=..., fill_color=...) from its "
            "@render_map."
        )


def _settings(resolved_id: str, session: Session, look: bool) -> Settings | None:
    """The map's recorded settings; None if there are none or they are not readable yet.

    Without a look to draw, settings that are no longer on the server are not an
    error: the update is sent as given.
    """
    try:
        with reactive.isolate():
            return settings_for(resolved_id, session)
    except SilentException:
        # The page has not sent the key of its settings yet
        return None
    except SafeException:
        if look:
            raise
        return None


def _own_names(settings: Settings, with_tooltips: bool) -> list[Any]:
    """What input_map() named, checked against a new outline."""
    return _name_checks(
        aes=settings.get("user_aes"),
        tooltips=settings.get("tooltips") if with_tooltips else None,
        mode=settings["mode"],
        arg=lambda s: f"input_map({s})",
    )


def _draw(settings: Settings, aes: AesType, fill_color: Mapping[str, str] | None) -> dict[str, Any]:
    """The map as the settings draw it with the update's look, as a payload.

    The look is the update layered over input_map(aes=), resolved through the wash.
    """
    upper = aes
    if fill_color is not None:
        fills = ByGroup(**{rid: ShapeAesthetic(fill_color=c) for rid, c in fill_color.items()})
        upper = layer_user_aes(aes, fills)
    combined = layer_user_aes(settings.get("user_aes"), upper)
    outline = settings["outline"]
    resolved_aes = settings["wash_config"].apply(combined, outline)
    view_box = settings.get("view_box") or outline.viewbox()

    # The legend's squares take their look from the map's aes
    legend = settings.get("legend")
    if legend is not None:
        outline, view_box, resolved_aes = apply_legend(
            legend, outline, view_box, resolved_aes, mode=settings["mode"]
        )
    return {
        "regions": _normalize_outline(outline.regions),
        # JS objects put integer-like keys first; the list keeps the outline's order
        "region_order": list(outline.regions),
        "view_box": " ".join(str(v) for v in view_box),
        "outline_metadata": outline.metadata_dict(view_box),
        "layers": outline.layers_dict(),
        "aes": build_aes_payload(resolved_aes, outline),
    }
