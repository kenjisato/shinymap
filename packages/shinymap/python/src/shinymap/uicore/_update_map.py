"""Update map function for Shiny.

This module provides the update_map function for updating
map components without full re-render.
"""

from typing import Any

from shiny.module import resolve_id
from shiny.session import Session, require_active_session

from ..aes._core import BaseAesthetic, ByGroup, ByState
from ..types import CountMap, TooltipMap

# Type alias for aes parameter
AesType = ByGroup | ByState | BaseAesthetic | None


def update_map(
    id: str,
    *,
    aes: AesType = None,
    value: CountMap = None,
    tooltips: TooltipMap = None,
    session: Session | None = None,
) -> None:
    """Change an input_map's selection from the server.

    ``update_map(id, value=...)`` sets the selection of an ``input_map``, for example
    to clear it with a button. To change the colors of a map as data changes, use
    ``output_map`` with ``@render_map``.

    Args:
        id: The map element ID.
        aes: Not usable yet: it does not update the look (#155).
        value: Selection state of an ``input_map``, as in ``input_map(value=)``;
            ``{}`` clears it.
        tooltips: Region tooltips. On an ``input_map``, pass ``value`` with it, or the
            selection goes back to the initial one (#155).
        session: A Session instance. If not provided, it is inferred via
            get_current_session().

    Examples:
        ```python
        from shinymap import update_map

        @reactive.effect
        @reactive.event(input.clear)
        def _():
            update_map("my_map", value={})  # clear the selection

        # Select two regions
        update_map("my_map", value={"region1": 1, "region2": 1})
        ```
    """
    session = require_active_session(session)

    # Build update payload (JS will convert snake_case to camelCase)
    updates: dict[str, Any] = {}

    if aes is not None:
        # For update_map, we pass the raw aes object/dict
        # JS handles conversion
        if isinstance(aes, (ByGroup, ByState, BaseAesthetic)):
            # Convert to dict for JSON serialization
            if isinstance(aes, ByGroup):
                updates["aes"] = {
                    k: v.to_js_dict() if hasattr(v, "to_js_dict") else v for k, v in aes.items()
                }
            elif isinstance(aes, ByState):
                updates["aes"] = aes.to_js_dict()
            else:
                updates["aes"] = {"base": aes.to_dict()}
        else:
            updates["aes"] = aes
    if value is not None:
        updates["value"] = value
    if tooltips is not None:
        updates["tooltips"] = tooltips

    if not updates:
        return  # Nothing to update

    # Resolve ID for Shiny module namespacing
    resolved = resolve_id(id)

    # Send custom message to JavaScript (JS handles snake_case to camelCase)
    msg = {"id": resolved, "updates": updates}
    session._send_message_sync({"custom": {"shinymap-update": msg}})
