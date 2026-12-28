"""Output map component for Shiny.

This module provides the internal _output_map function that creates
output map containers.
"""

import sys
from collections.abc import Mapping, MutableMapping
from types import TracebackType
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


class OutputMapTags(TagList):
    """What ``output_map()`` returns: its container, and, in Shiny Express, a
    ``with`` block around the ``@render_map`` that fills it.

    The block works like Express's own containers: while it runs it collects
    what the app displays. On exit it checks that the block displayed the one
    ``@render_map`` with the block's ID and places the container once. The render
    function reads this call's settings from the registry, which keeps each
    session's own (Express runs the app file per session; #71).
    ``with output_map(...) as out:`` binds this object, and
    ``StillLife(..., map=out)`` draws with the same settings.
    """

    def __init__(self, *args: Any, id: str, settings: Mapping[str, Any]) -> None:
        super().__init__(*args)
        self._id = id
        self._settings = settings
        self._collected: list[object] = []
        self._previous_hook: Any = None

    # UserList rebuilds slices, repeats and copies with ``self.__class__(data)``,
    # which lacks ``id=`` and ``settings=``; these give a plain TagList instead.
    def __getitem__(self, i: Any) -> Any:  # type: ignore[override]
        if isinstance(i, slice):
            return TagList(*self.data[i])
        return self.data[i]

    def __mul__(self, n: int) -> TagList:  # type: ignore[override]
        return TagList(*(self.data * n))

    __rmul__ = __mul__  # type: ignore[assignment]

    def copy(self) -> TagList:  # type: ignore[override]
        return TagList(*self.data)

    def __enter__(self) -> "OutputMapTags":
        self._collected = []
        self._previous_hook = sys.displayhook
        sys.displayhook = self._collect
        return self

    def _collect(self, value: object) -> None:
        if value is not None:
            self._collected.append(value)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        sys.displayhook = self._previous_hook
        if exc_type is not None:
            return  # let the exception propagate; place nothing
        from ._render_map import _MapRenderer

        renderers = [x for x in self._collected if isinstance(x, _MapRenderer)]
        others = [x for x in self._collected if not isinstance(x, _MapRenderer)]
        expected = (
            f"`with output_map({self._id!r}):` displays only one `@render_map def {self._id}()`"
        )
        if others:
            raise TypeError(f"{expected}; found {type(others[0]).__name__}.")
        if not renderers:
            raise TypeError(f"{expected}; found no @render_map.")
        if len(renderers) > 1 or renderers[0].output_id != self._id:
            names = ", ".join(f"def {r.output_id}()" for r in renderers)
            raise TypeError(f"{expected}; found @render_map {names}.")
        sys.displayhook(TagList(*self))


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
) -> OutputMapTags:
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
        The output container (a TagList, also a ``with`` block in Express).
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
    return OutputMapTags(
        _dependency(),
        div(
            div(id=resolved, class_="shinymap-output", style="width: 100%; height: 100%;"),
            page_key,
            id=f"shinymap-container-{resolved}",
            class_=_class_names("shinymap-output-container", class_),
            style=css(**_merge_styles(width, height, style)),
        ),
        id=id,
        settings=static_params,
    )
