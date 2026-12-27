"""Wash factory for creating configured map functions with custom default aesthetics.

Wash() is like preparing a watercolor canvas - it sets the foundational
layer that all maps in your app will build upon.
"""

from __future__ import annotations

from collections.abc import Callable, MutableMapping
from dataclasses import dataclass, fields, replace
from typing import TYPE_CHECKING, Any, Literal

from ..aes._core import (
    BaseAesthetic,
    ByGroup,
    ByState,
    IndexedAesthetic,
    LineAesthetic,
    PathAesthetic,
    ShapeAesthetic,
    TextAesthetic,
)
from ..mode import Display, ModeType, normalize_mode
from ..types import MISSING, MissingType
from ._util import _name_checks, _raise_unknown_names, _warn_unknown_names

if TYPE_CHECKING:
    from htmltools import TagList

    from .._legend import Legend
    from .._map import MapBuilder
    from .._swatches import Swatches
    from ..outline import Outline
    from ._output_map import OutputMapTags
    from ._render_map import _MapRenderer

# Type alias for Wash() aesthetic parameters
# Accepts ByState, single aesthetic, dict shorthand, None, or MISSING
WashAestheticParam = ByState | BaseAesthetic | dict[str, Any] | None | MissingType

# Type alias for input_map/output_map aes parameter
# Accepts ByGroup for group-wise configuration, or simpler forms
AesParam = ByGroup | ByState | BaseAesthetic | None | MissingType


def _normalize_to_by_state[T: BaseAesthetic](
    value: ByState[T] | T | dict[str, Any] | None | MissingType,
    dict_converter: Callable[[dict[str, Any]], T],
) -> ByState[T] | None | MissingType:
    """Normalize a wash aesthetic parameter to ByState.

    - MISSING -> MISSING (inherit library defaults)
    - None -> None (no look of this wash: the built-in base, no select or hover)
    - dict -> ByState(base=dict_converter(dict))
    - BaseAesthetic -> ByState(base=aesthetic)
    - ByState -> pass through
    """
    if isinstance(value, MissingType):
        return MISSING
    if value is None:
        return None
    if isinstance(value, ByState):
        return value
    if isinstance(value, dict):
        return ByState(base=dict_converter(value))
    # Single aesthetic -> wrap as base only
    return ByState(base=value)


def element_kind(aes: Any) -> str | None:
    """Element type ("shape", "line", "text") an aesthetic is written for, if known."""
    if isinstance(aes, ByState):
        for state in (aes.base, aes.select, aes.hover):
            if isinstance(state, BaseAesthetic):
                return element_kind(state)
        return None
    if isinstance(aes, PathAesthetic):
        # A kind-less Path resolves against the shape default, like __all does
        return aes.kind if isinstance(aes.kind, str) else "shape"
    if isinstance(aes, ShapeAesthetic):
        return "shape"
    if isinstance(aes, LineAesthetic):
        return "line"
    if isinstance(aes, TextAesthetic):
        return "text"
    return None


def as_user_bygroup(aes: Any) -> ByGroup:
    """Normalize a user aes argument (unresolved) into a ByGroup.

    ByState and single aesthetics apply to every region (``__all``).
    """
    if aes is None or isinstance(aes, MissingType):
        return ByGroup()
    if isinstance(aes, ByGroup):
        return aes
    if isinstance(aes, (ByState, BaseAesthetic)):
        return ByGroup(__all=aes)
    if isinstance(aes, dict):
        raise TypeError(
            "aes no longer accepts a dict. Use aes objects instead, e.g. "
            "aes.ByGroup(region_id=aes.Shape(fill_color='#f00')) or aes.Shape(...)."
        )
    if isinstance(aes, IndexedAesthetic):
        raise TypeError(
            "aes= does not take aes.Indexed; give it to the mode instead, e.g. "
            "mode=Cycle(n=3, aes=aes.Indexed(...))."
        )
    raise TypeError(f"Unsupported aes type: {type(aes).__name__}")


def _fill_unset(state: BaseAesthetic, wash_state: BaseAesthetic | None) -> BaseAesthetic:
    """Fill the properties a user's select/hover leaves unset from the wash's.

    Unlike ``resolve``, this keeps PARENT expressions: they refer to the region's
    base (or, for hover, its select), which the render chain supplies (#82).
    Without a wash look, unset properties also come from that chain.
    """
    if wash_state is None:
        return state
    return replace(
        state,
        **{
            f.name: getattr(wash_state, f.name)
            for f in fields(state)
            if isinstance(getattr(state, f.name), MissingType) and hasattr(wash_state, f.name)
        },
    )


def _layer_by_state(lower: Any, upper: Any) -> Any:
    """Layer one user entry over another, state by state (both unresolved).

    ``base``, ``select`` and ``hover`` each inherit field by field (PARENT
    expressions are kept, to be resolved against the region's base when drawn).
    MISSING in ``upper`` keeps ``lower``; None in ``upper`` disables.
    """
    if isinstance(upper, MissingType):
        return lower
    if isinstance(lower, MissingType) or lower is None or upper is None:
        return upper
    lo = ByState(base=lower) if isinstance(lower, BaseAesthetic) else lower
    up = ByState(base=upper) if isinstance(upper, BaseAesthetic) else upper

    if isinstance(up.base, MissingType):
        base = lo.base
    elif isinstance(up.base, BaseAesthetic) and isinstance(lo.base, BaseAesthetic):
        base = up.base.resolve(lo.base)
    else:
        base = up.base
    return ByState(
        base=base, select=_layer_state(lo.select, up.select), hover=_layer_state(lo.hover, up.hover)
    )


def _layer_state(lower: Any, upper: Any) -> Any:
    """Layer a select or hover look field by field, keeping PARENT expressions."""
    if isinstance(upper, MissingType):
        return lower
    if isinstance(upper, BaseAesthetic) and isinstance(lower, BaseAesthetic):
        return _fill_unset(upper, lower)
    return upper


def layer_user_aes(lower: Any, upper: Any) -> ByGroup:
    """Layer a user aes (e.g. from Map()) over another (e.g. from output_map()).

    Both are unresolved; resolve the result with ``WashConfig.apply``.
    """
    lo = as_user_bygroup(lower)
    up = as_user_bygroup(upper)
    # Keys the upper layer sets come last: among overlapping groups the later-written
    # one wins, and the upper layer (e.g. Map()) must win over the lower one.
    keys = [k for k in lo.keys() if k not in up] + list(up.keys())
    return ByGroup(**{k: _layer_by_state(lo.get(k, MISSING), up.get(k, MISSING)) for k in keys})


@dataclass
class WashConfig:
    """Configuration created by Wash() for use by map functions.

    Stores normalized ByState for each element type. You get one as a wash's
    ``config``; you do not need to build it yourself.

    Examples:
        ```pycon
        >>> from shinymap import Wash, aes
        >>> config = Wash(shape=aes.Shape(fill_color="aliceblue")).config
        >>> config.get_by_state_for_kind("shape").base.fill_color
        'aliceblue'

        ```
    """

    shape: ByState[ShapeAesthetic] | None | MissingType
    line: ByState[LineAesthetic] | None | MissingType
    text: ByState[TextAesthetic] | None | MissingType

    def get_by_state_for_kind(self, kind: str) -> ByState:
        """Get the ByState for a given element kind.

        The base is this wash's base for the kind, or the library's built-in base
        when the wash sets none. Select and hover are this wash's, or None (no look)
        when the wash does not set them: a wash starts blank (#170).

        Args:
            kind: Element kind ("shape", "line", or "text")

        Returns:
            Complete ByState with all layers filled
        """
        from ..aes import _defaults as aes_defaults

        # Get wash config for this kind
        # Type annotations for variables that get assigned in branches
        wash_state: (
            ByState[ShapeAesthetic]
            | ByState[LineAesthetic]
            | ByState[TextAesthetic]
            | None
            | MissingType
        )
        lib_base: BaseAesthetic

        if kind == "line":
            wash_state = self.line
            lib_base = aes_defaults.line
        elif kind == "text":
            wash_state = self.text
            lib_base = aes_defaults.text
        else:  # "shape" or default
            wash_state = self.shape
            lib_base = aes_defaults.shape

        # Build complete ByState with defaults
        base: BaseAesthetic
        select: BaseAesthetic | None
        hover: BaseAesthetic | None

        if isinstance(wash_state, ByState):
            base = wash_state.base if isinstance(wash_state.base, BaseAesthetic) else lib_base
            if kind == "text":
                # The browser has no text defaults of its own: it would fill what
                # the text base leaves unset from its shape defaults, giving text
                # a stroke (#131). Send the text base complete.
                base = _fill_unset(base, lib_base)
            # A state the wash does not set has no look, like one set to None
            select = wash_state.select if isinstance(wash_state.select, BaseAesthetic) else None
            hover = wash_state.hover if isinstance(wash_state.hover, BaseAesthetic) else None
        else:
            base = lib_base
            select = None
            hover = None

        return ByState(base=base, select=select, hover=hover)

    def get_base_for_kind(self, kind: str) -> BaseAesthetic | None:
        """Get the base aesthetic for a given element kind.

        Args:
            kind: Element kind ("shape", "line", or "text")

        Returns:
            The base aesthetic if available, None otherwise
        """
        by_state = self.get_by_state_for_kind(kind)
        if isinstance(by_state.base, BaseAesthetic):
            return by_state.base
        return None

    def apply(
        self,
        aes: ByGroup | ByState | BaseAesthetic | None | MissingType,
        outline: Outline,
    ) -> ByGroup:
        """Apply user aesthetic on top of this wash config's defaults.

        Resolves MISSING (group inheritance) and fills in wash defaults.
        RelativeExpr values are NOT resolved - they are preserved for JavaScript
        runtime resolution.

        Args:
            aes: User's aesthetic (ByGroup, ByState, BaseAesthetic, None, or MISSING)
            outline: Outline object with regions and metadata

        Returns:
            Fully resolved ByGroup with all entries having complete ByState values.
            RelativeExpr values are preserved (not resolved).

        Examples:
            ```pycon
            >>> from shinymap import Wash, aes, PARENT, Outline
            >>> wc = Wash(shape=aes.ByState(
            ...     base=aes.Shape(fill_color="gainsboro", stroke_width=1.0),
            ...     hover=aes.Shape(stroke_width=PARENT.stroke_width + 1),
            ... ))
            >>> outline = Outline.from_dict({"r1": "M 0 0 L 10 10"})
            >>> resolved = wc.config.apply(aes.Shape(fill_color="royalblue"), outline)
            >>> resolved["__all"].base.fill_color
            'royalblue'
            >>> resolved["__all"].base.stroke_width  # inherited from wash
            1.0
            >>> # hover.stroke_width is still RelativeExpr (not resolved)

            ```
        """
        # Get region types and groups from outline
        region_types = outline.region_types()
        geo_groups = outline.groups()

        def resolve_path_kind(aesthetic: BaseAesthetic) -> BaseAesthetic:
            """Resolve PathAesthetic.kind against wash config defaults."""
            if isinstance(aesthetic, PathAesthetic) and not isinstance(aesthetic.kind, MissingType):
                parent = self.get_base_for_kind(aesthetic.kind)
                if parent is not None:
                    return aesthetic.resolve(parent)
            return aesthetic

        def resolve_by_state(
            user_by_state: ByState | BaseAesthetic | None | MissingType,
            element_type: str,
        ) -> ByState:
            """Resolve a user ByState against wash defaults for element type.

            MISSING values inherit from wash. RelativeExpr is NOT resolved.
            """
            wash_by_state = self.get_by_state_for_kind(element_type)
            # get_by_state_for_kind guarantees base is always BaseAesthetic (never MISSING)
            assert isinstance(wash_by_state.base, BaseAesthetic)
            resolved_base: BaseAesthetic = wash_by_state.base
            resolved_select: BaseAesthetic | None = (
                wash_by_state.select if isinstance(wash_by_state.select, BaseAesthetic) else None
            )
            resolved_hover: BaseAesthetic | None = (
                wash_by_state.hover if isinstance(wash_by_state.hover, BaseAesthetic) else None
            )

            if isinstance(user_by_state, ByState):
                # Apply user base
                if isinstance(user_by_state.base, BaseAesthetic):
                    user_base = resolve_path_kind(user_by_state.base)
                    resolved_base = user_base.resolve(resolved_base)

                # Apply user select
                if not isinstance(user_by_state.select, MissingType):
                    if user_by_state.select is None:
                        resolved_select = None
                    elif isinstance(user_by_state.select, BaseAesthetic):
                        user_select = resolve_path_kind(user_by_state.select)
                        resolved_select = _fill_unset(user_select, resolved_select)

                # Apply user hover
                if not isinstance(user_by_state.hover, MissingType):
                    if user_by_state.hover is None:
                        resolved_hover = None
                    elif isinstance(user_by_state.hover, BaseAesthetic):
                        user_hover = resolve_path_kind(user_by_state.hover)
                        resolved_hover = _fill_unset(user_hover, resolved_hover)

            elif isinstance(user_by_state, BaseAesthetic):
                # Single aesthetic applies as base only
                user_base = resolve_path_kind(user_by_state)
                resolved_base = user_base.resolve(resolved_base)

            # NOTE: We do NOT resolve RelativeExpr here - that's done by JavaScript

            return ByState(
                base=resolved_base,
                select=resolved_select,
                hover=resolved_hover,
            )

        # Normalize user aes to ByGroup; a wrong type raises TypeError (#159)
        user_by_group = as_user_bygroup(aes)

        def applies_to(entry: Any, kind: str) -> bool:
            """Whether a less specific entry may pass its properties to ``kind``."""
            entry_kind = element_kind(entry)
            return entry_kind is None or entry_kind == kind

        def cascade(*entries: Any, kind: str) -> Any:
            """Layer the user's entries, most specific first, before the wash.

            A more specific entry overrides only the properties it sets; the rest
            come from the user's less specific entries (group, type, __all) and
            only then from the wash (see _layer_by_state for the per-state rules).
            """
            result: Any = MISSING
            for i, entry in reversed(list(enumerate(entries))):
                # The entry itself always applies; inherited ones only to their kind
                if isinstance(entry, MissingType) or (i > 0 and not applies_to(entry, kind)):
                    continue
                result = (
                    entry if isinstance(result, MissingType) else _layer_by_state(result, entry)
                )
            return result

        def group_entries(region_id: str) -> list[Any]:
            """User entries of the groups holding the region, in ByGroup order.

            The order is the user's: a group written later in ByGroup wins a
            conflict, whatever the order of the outline's _metadata.groups.
            """
            return [
                entry
                for name, entry in user_by_group.items()
                if region_id in geo_groups.get(name, ())
            ]

        # Build result ByGroup
        result_entries: dict[str, ByState | BaseAesthetic | None | MissingType] = {}

        # 1. Always add __all (from wash defaults + user __all if present)
        user_all = user_by_group.get("__all", MISSING)
        result_entries["__all"] = resolve_by_state(user_all, "shape")

        # 2. Add type defaults
        # Always add if wash config defines the type OR if user explicitly provides it
        # This ensures Wash(line=...) gets applied to __line elements
        for type_key, wash_attr in [
            ("__shape", self.shape),
            ("__line", self.line),
            ("__text", self.text),
        ]:
            user_type = user_by_group.get(type_key, MISSING)
            elem_type = type_key[2:]  # Remove "__" prefix

            # A user-level __all (e.g. aes=aes.Shape(...)) must beat the wash's
            # type default, which JS looks up before __all. One written for no
            # kind (aes.ByState(select=None)) applies to every kind (#149).
            if not isinstance(user_all, MissingType) and applies_to(user_all, elem_type):
                user_type = cascade(user_type, user_all, kind=elem_type)

            # Add entry if:
            # - user explicitly provided it, OR
            # - wash config has a non-MISSING value for this type
            # __text is always sent, for the same reason as in get_by_state_for_kind:
            # without it the browser draws text with the __all (shape) look.
            if (
                type_key == "__text"
                or not isinstance(user_type, MissingType)
                or not isinstance(wash_attr, MissingType)
            ):
                result_entries[type_key] = resolve_by_state(user_type, elem_type)

        # 3. Add group entries
        for group_name in geo_groups:
            user_group = user_by_group.get(group_name, MISSING)
            if not isinstance(user_group, MissingType):
                # Groups default to shape type
                chain = cascade(
                    user_group, user_by_group.get("__shape", MISSING), user_all, kind="shape"
                )
                result_entries[group_name] = resolve_by_state(chain, "shape")

        # 4. Add individual region entries
        for region_id in outline.regions:
            user_region = user_by_group.get(region_id, MISSING)
            in_groups = group_entries(region_id)
            elem_type = region_types.get(region_id, "shape")
            # A region gets its own merged entry when the group entry cannot stand
            # in for it: it is in several groups with entries (JS looks up one entry
            # per region, so the merge has to be here), or it is not a shape (group
            # entries are resolved as shapes, with __shape, not its own type).
            if (
                not isinstance(user_region, MissingType)
                or len(in_groups) > 1
                or (in_groups and elem_type != "shape")
            ):
                chain = cascade(
                    user_region,
                    *reversed(in_groups),  # most specific first: the last written
                    user_by_group.get(f"__{elem_type}", MISSING),
                    user_all,
                    kind=elem_type,
                )
                result_entries[region_id] = resolve_by_state(chain, elem_type)

        return ByGroup(**result_entries)


class WashResult:
    """Functions configured by Wash().

    Provides configured versions of input_map, output_map, and render_map
    that use the Wash's default aesthetics. ``Wash()`` returns one, and
    ``shinymap.default_wash`` is one.

    Examples:
        ```pycon
        >>> from shinymap import Outline, StillLife, Wash, aes
        >>> wash = Wash(shape=aes.Shape(fill_color="aliceblue"))
        >>> outline = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})
        >>> StillLife(wash.build(outline)).aes("a")["fill_color"]
        'aliceblue'

        ```
    """

    def __init__(self, config: WashConfig) -> None:
        self.config = config

    def glaze(
        self,
        *,
        shape: WashAestheticParam = MISSING,
        line: WashAestheticParam = MISSING,
        text: WashAestheticParam = MISSING,
    ) -> WashResult:
        """Make a new wash from this one, changing only what you pass.

        In watercolor, a glaze is a transparent layer painted over a dried wash:
        what you paint changes, and the wash shows through everywhere else.

        Use it to change a few colors and keep the rest of a look, for example
        ``default_wash.glaze(shape=aes.Shape(fill_color="aliceblue"))``: hovered
        and selected regions keep the default look. ``Wash()`` instead starts
        blank, with no hover or selection look unless you set one.

        What you pass is laid over this wash property by property, in each
        state: a property you set replaces this wash's, the others are kept.
        A state you leave out (``select``, ``hover``) keeps this wash's look,
        and one set to ``None`` has no look. A kind you leave out (``shape``,
        ``line``, ``text``) is kept as it is; a kind set to ``None`` drops this
        wash's look for it and gets what ``Wash()`` gives: the built-in base look
        and no select or hover look. This wash is not changed.

        Args:
            shape: The same values as in ``Wash()``: an ``aes.ByState``, one
                aesthetic (the base look), a dict shorthand for the base look,
                or None.
            line: Same value types as ``shape``.
            text: Same value types as ``shape``.

        Returns:
            A new wash, with the same methods (``input_map``, ``output_map``,
                ``render_map``, ``build``, ``swatches``).

        Examples:
            ```pycon
            >>> from shinymap import aes, default_wash
            >>> wc = default_wash.glaze(shape=aes.Shape(fill_color="aliceblue"))
            >>> wc.config.shape.base.fill_color
            'aliceblue'
            >>> wc.config.shape.select == default_wash.config.shape.select
            True

            ```
        """

        def glaze_kind(current: Any, new: Any, from_dict: Callable[[dict[str, Any]], Any]) -> Any:
            new = _normalize_to_by_state(new, from_dict)
            if isinstance(new, MissingType):
                return current
            return _layer_by_state(current, new)

        return WashResult(
            WashConfig(
                shape=glaze_kind(self.config.shape, shape, ShapeAesthetic.from_dict),
                line=glaze_kind(self.config.line, line, LineAesthetic.from_dict),
                text=glaze_kind(self.config.text, text, TextAesthetic.from_dict),
            )
        )

    def build(
        self,
        outline: Outline,
        *,
        mode: ModeType | Display | None = None,
        aes: AesParam = MISSING,
        value: dict[str, int] | None = None,
        tooltips: dict[str, str] | None = None,
        view_box: tuple[float, float, float, float] | None = None,
        layers: dict[str, list[str]] | None = None,
        legend: Legend | None = None,
    ) -> "MapBuilder":  # noqa: UP037
        """Create a MapBuilder with wash aesthetics applied.

        This is the entry point for static analysis via StillLife:
        - Create a MapBuilder with resolved aesthetics
        - Pass to StillLife for aesthetic inspection
        - Use StillLife.to_svg() for static SVG export

        Args:
            outline: Outline object with regions and metadata
            mode: Mode the picture represents (e.g. ``Cycle(n=4, aes=aes.Indexed(...))``).
                Needed for indexed aesthetics; selection-only pictures can omit it.
            aes: Aesthetic overrides (merged with wash defaults)
            value: Region values (determines selection state, or the index for
                indexed aesthetics)
            tooltips: Region tooltips
            view_box: Override viewBox tuple
            layers: Layer configuration
            legend: A ``Legend`` drawn beside the map

        Returns:
            MapBuilder with _outline and _resolved_aes populated for StillLife

        Examples:
            >>> from shinymap import Wash, StillLife, aes, Outline
            >>> wc = Wash(shape=aes.Shape(fill_color="gainsboro"))
            >>> outline = Outline.from_dict({"a": "M 0 0 L 10 10"})
            >>> builder = wc.build(outline, value={"a": 1})
            >>> pic = StillLife(builder)
            >>> pic.aes("a")["fill_color"]
            'gainsboro'
        """
        # Draws a picture, like Map(): unknown names warn and are ignored (#169)
        _warn_unknown_names(
            outline,
            "Wash.build",
            _name_checks(value=value, tooltips=tooltips, aes=aes, layers=layers, mode=mode),
        )
        builder = self._build(
            outline,
            mode=mode,
            aes=aes,
            value=value,
            tooltips=tooltips,
            view_box=view_box,
            layers=layers,
        )
        if legend is not None:
            builder = builder.with_legend(legend)
        return builder

    def _build(
        self,
        outline: Outline,
        *,
        mode: ModeType | Display | None = None,
        aes: AesParam = MISSING,
        value: dict[str, int] | None = None,
        tooltips: dict[str, str] | None = None,
        view_box: tuple[float, float, float, float] | None = None,
        layers: dict[str, list[str]] | None = None,
    ) -> MapBuilder:
        """``build`` without checking names (swatches draw the user's aes on samples)."""
        from .._map import MapBuilder

        # Resolve aes against wash config
        resolved_aes = self.config.apply(aes, outline)

        # Merge layers with outline metadata
        merged_outline = outline.merge_layers(layers)

        # Create MapBuilder with private fields populated for StillLife
        builder = MapBuilder(
            merged_outline.main_regions(),
            tooltips=tooltips,
            view_box=view_box or outline.viewbox(),
            _outline=merged_outline,
            _resolved_aes=resolved_aes,
            _mode=normalize_mode(mode) if isinstance(mode, str) else mode,
        )

        # Aes added later (with_fill_color, with_aes) is layered over this aes and
        # resolved through the same wash, as Map() does (#236)
        builder._aes = None if isinstance(aes, MissingType) else aes
        builder._wash_config = self.config
        if value is not None:
            builder = builder.with_value(value)

        return builder

    def swatches(
        self,
        mode: ModeType | Display = "multiple",
        *,
        aes: AesParam = MISSING,
    ) -> "Swatches":  # noqa: UP037
        """Check the look of a map before you use it.

        Takes the ``mode=`` and ``aes=`` you are about to give ``input_map`` /
        ``output_map`` and draws a sample of each kind of region (shape, line,
        text) in each state: the hovered look (samples with a mouse pointer)
        above the look without hover, in a column per value the mode can take
        (not selected / selected; each ``Count`` or ``Cycle`` value; each
        ``Display`` index). Each sample is drawn by ``StillLife``, so the map
        looks the same. Once the swatches look right, pass the same ``mode`` and
        ``aes`` to the map.

        Args:
            mode: The map's mode. ``Count`` shows 0 … k−1 and "≥ k", where k
                is ``max_count`` or the last ``Indexed`` entry (1 without one):
                from k on, every count looks the same. A legend shows the same
                values.
            aes: The map's ``aes``.

        Returns:
            ``Swatches``: displays in Jupyter and Quarto; ``to_svg()`` gives the SVG.

        Examples:
            ```pycon
            >>> from shinymap import aes, input_map, swatches
            >>> from shinymap.mode import Cycle
            >>> from shinymap.aes.color import HUE_CYCLE_4
            >>> mode = Cycle(n=4, aes=aes.Indexed(fill_color=HUE_CYCLE_4))
            >>> look = aes.ByState(hover=aes.Shape(stroke_color="black", stroke_width=2))
            >>> sw = swatches(mode, aes=look)  # check: displays in Jupyter and Quarto
            >>> sw.to_svg().startswith("<svg")
            True
            >>> # then use the same mode and look:
            >>> # input_map("rating", outline, mode=mode, aes=look)

            ```
        """
        from .._swatches import Swatches

        return Swatches(self, mode, aes)

    def input_map(
        self,
        id: str,
        outline: Outline,
        mode: Literal["single", "multiple"] | ModeType,
        *,
        tooltips: dict[str, str] | None = None,
        aes: AesParam = MISSING,
        value: dict[str, int] | None = None,
        view_box: tuple[float, float, float, float] | None = None,
        layers: dict[str, list[str]] | None = None,
        legend: Legend | None = None,
        raw: bool = False,
        width: str | None = "100%",
        height: str | None = "320px",
        class_: str | None = None,
        style: MutableMapping[str, str] | None = None,
    ) -> TagList:
        """A map whose regions the user clicks to choose, as a Shiny input.

        ``shinymap.input_map`` exports this method, bound to `default_wash`;
        a `Wash` you make has the same method with its own look.

        ``input.<id>()`` depends on the mode:

        - ``"single"`` / ``Single()``: the selected region ID (``str``), or
          ``None`` when nothing is selected, as before the first click.
        - ``"multiple"`` / ``Multiple()``: a ``tuple[str, ...]`` of selected
          region IDs, ``()`` before the first click, like
          ``ui.input_checkbox_group``. The order is not meaningful; sort it if it
          matters.
        - ``Cycle()`` / ``Count()``: a ``dict[str, int]`` from region ID to its
          count.

        With ``raw=True`` every mode gives the ``dict[str, int]``.

        The map fills a box of ``width`` by ``height`` (``"100%"`` by
        ``"320px"`` by default) and keeps the outline's aspect ratio, centered in
        the box, so the height is enough to size it.

        Args:
            id: Input ID for Shiny
            outline: Outline object
            mode: Interaction mode ("single", "multiple", or Mode class instance)
            tooltips: Region tooltips as {region_id: tooltip_text}
            aes: Aesthetic overrides (ByGroup, ByState, or BaseAesthetic).
                Merged with Wash defaults.
            value: Initial selection state as {region_id: count}, e.g.
                ``{"r1": 1}`` to start with ``r1`` selected
            view_box: Override viewBox tuple
            layers: Region or group IDs per layer, e.g.
                ``{"underlay": [...], "overlay": [...], "annotation": [...], "hidden": [...]}``
            legend: A ``Legend`` drawn beside the map, e.g. ``Legend()`` for a
                square per value the mode can take
            raw: If True, return raw dict[str, int] value instead of transformed
                types (str for single, tuple for multiple). Useful when you need
                consistent dict format regardless of mode.
            width: Container width (CSS)
            height: Container height (CSS)
            class_: Additional CSS classes
            style: Additional inline styles

        Returns:
            TagList with the map component

        Raises:
            ValueError: ``tooltips``, ``value``, ``layers``, the mode's
                ``selected`` or a group in ``aes`` names a region, group or
                layer the outline does not have.

        Examples:
            ```pycon
            >>> from shinymap import Outline, input_map
            >>> outline = Outline.from_dict({
            ...     "a": "M 0 0 L 10 0 L 10 10 Z",
            ...     "b": "M 0 0 L 0 10 L 10 10 Z",
            ... })
            >>> _ = input_map(
            ...     "region",
            ...     outline,
            ...     mode="multiple",
            ...     tooltips={"a": "Region A", "b": "Region B"},
            ...     value={"a": 1},
            ... )

            ```

            In the server, ``input.region()`` is ``("a",)`` until the user
            clicks.
        """
        from ._input_map import _input_map

        # Names fixed at startup must be in the map (#169)
        _raise_unknown_names(
            outline,
            f'input_map("{id}")',
            _name_checks(value=value, tooltips=tooltips, aes=aes, layers=layers, mode=mode),
        )

        # Resolve aes against wash config
        resolved_aes = self.config.apply(aes, outline)

        return _input_map(
            id,
            outline,
            mode,
            resolved_aes,
            tooltips,
            value,
            view_box,
            layers,
            raw,
            width,
            height,
            class_,
            style,
            legend=legend,
            wash_config=self.config,
            user_aes=aes,
        )

    def output_map(
        self,
        id: str,
        outline: Outline | None = None,
        *,
        mode: Display | None = None,
        aes: AesParam = MISSING,
        tooltips: dict[str, str] | None = None,
        view_box: tuple[float, float, float, float] | None = None,
        layers: dict[str, list[str]] | None = None,
        legend: Legend | None = None,
        width: str | None = "100%",
        height: str | None = "320px",
        class_: str | None = None,
        style: MutableMapping[str, str] | None = None,
    ) -> OutputMapTags:
        """The place in the UI where a `render_map` output is drawn.

        ``shinymap.output_map`` exports this method, bound to `default_wash`;
        a `Wash` you make has the same method with its own look. The
        ``@render_map`` function with the same name as ``id`` fills it with a
        `Map`. Give the outline here or in ``Map(outline)``.

        The map fills a box of ``width`` by ``height`` (``"100%"`` by
        ``"320px"`` by default) and keeps the outline's aspect ratio, centered in
        the box.

        In Shiny Express, write it as a ``with`` block around the ``@render_map``
        that fills it. The block displays that one render function; anything
        else it would display (a UI element, a bare expression) raises
        ``TypeError``. Code that displays nothing, such as an assignment or a
        ``@reactive.calc``, may sit in the block:

        ```python
        with output_map("result", outline, mode=Display(clickable=True)):

            @render_map
            def result():
                return Map(fill_color={"a": "orange"})
        ```

        ``with output_map(...) as out:`` also keeps what ``output_map()``
        returns, so ``StillLife(..., map=out)`` can draw the map with the same
        settings. In Core, assign it in the UI: ``out = output_map(...)``.

        Args:
            id: Output ID (must match @render_map function name)
            outline: Outline object
            mode: Display mode with optional indexed aesthetics.
                  Use Display(aes=aes.Indexed(...)) to prepopulate the
                  value-to-color mapping in the UI declaration.
            aes: Group-wise aesthetic overrides
            tooltips: Optional static tooltips
            view_box: Optional viewBox tuple
            layers: Region or group IDs per layer, e.g.
                ``{"underlay": [...], "overlay": [...], "annotation": [...], "hidden": [...]}``
            legend: A ``Legend`` drawn beside the map. Each ``@render_map``
                draw shows the scale of that draw's ``Map(fill_color=...)``;
                ``Map(legend=...)`` replaces it.
            width: Container width (CSS)
            height: Container height (CSS)
            class_: Additional CSS classes
            style: Additional inline styles

        Returns:
            The output container, a TagList; in Express also usable with
            ``with``. Pass it to ``StillLife(map=)``.

        Raises:
            ValueError: ``tooltips``, ``layers``, or a group in ``aes`` or the
                mode's ``aes`` names a region, group or layer the outline does
                not have. Given no ``outline``, the map is checked when
                ``@render_map`` first draws it, and the error is raised there.

        Examples:
            ```pycon
            >>> from shinymap import output_map, aes, Outline
            >>> from shinymap.mode import Display
            >>> outline = Outline.from_dict({"r1": "M 0 0 L 10 10"})

            >>> # Prepopulate color scale in UI declaration
            >>> _ = output_map(
            ...     "status_map",
            ...     outline,
            ...     mode=Display(aes=aes.Indexed(
            ...         fill_color=["whitesmoke", "khaki", "orange", "firebrick"]
            ...     ))
            ... )

            ```
        """
        from ._output_map import _output_map

        # Default mode if not provided
        if mode is None:
            mode = Display()

        # Resolve aes against wash config (outline required for resolution)
        if outline is not None:
            # Names fixed at startup must be in the map (#169); without an
            # outline, @render_map / StillLife(map_id=) check them at the first draw
            _raise_unknown_names(
                outline,
                f'output_map("{id}")',
                _name_checks(tooltips=tooltips, aes=aes, layers=layers, mode=mode),
            )
            resolved_aes = self.config.apply(aes, outline)
        else:
            # No outline - create empty ByGroup (will be populated later)
            resolved_aes = ByGroup()

        return _output_map(
            id,
            outline,
            mode,
            resolved_aes,
            tooltips,
            view_box,
            layers,
            width,
            height,
            class_,
            style,
            wash_config=self.config,
            user_aes=aes,
            legend=legend,
        )

    def render_map(self, fn: Callable | None = None) -> _MapRenderer:
        """Decorator for the server function that draws an `output_map`.

        ``shinymap.render_map`` exports this method, bound to `default_wash`.
        The decorated function's name is the output ID, and it returns a `Map`. The look
        comes from the `output_map` with that ID (its wash and ``aes``), with
        the `Map`'s own ``aes`` and ``fill_color`` layered on top.

        In Shiny Express, define it inside ``with output_map(...):`` (see
        `output_map`). On its own it places ``output_map(<id>)`` of this wash, with
        ``Display()`` and the outline given to ``Map(outline)``; size it with
        ``@express.output_args(height=...)``.

        Args:
            fn: The function to decorate; returns a `Map` (or `MapBuilder`).

        Returns:
            A Shiny render function (a ``Renderer``).

        Examples:
            ```python
            from shiny import App, ui
            from shinymap import Map, Outline, output_map, render_map

            outline = Outline.from_dict({
                "a": "M 0 0 L 10 0 L 10 10 Z",
                "b": "M 0 0 L 0 10 L 10 10 Z",
            })

            app_ui = ui.page_fluid(output_map("counts", outline))

            def server(input, output, session):
                @render_map
                def counts():
                    return Map(fill_color={"a": "khaki", "b": "orange"})

            app = App(app_ui, server)
            ```
            The same in Shiny Express:

            ```python
            from shinymap import Map, Outline, output_map, render_map

            outline = Outline.from_dict({
                "a": "M 0 0 L 10 0 L 10 10 Z",
                "b": "M 0 0 L 0 10 L 10 10 Z",
            })

            with output_map("counts", outline):

                @render_map
                def counts():
                    return Map(fill_color={"a": "khaki", "b": "orange"})
            ```
        """
        from ._render_map import _MapRenderer

        return _MapRenderer(fn, wash=self)


def Wash(
    *,
    shape: ByState[ShapeAesthetic] | ShapeAesthetic | dict[str, Any] | None | MissingType = MISSING,
    line: ByState[LineAesthetic] | LineAesthetic | dict[str, Any] | None | MissingType = MISSING,
    text: ByState[TextAesthetic] | TextAesthetic | dict[str, Any] | None | MissingType = MISSING,
) -> WashResult:
    """Create configured map functions with custom default aesthetics.

    Wash() is like preparing a watercolor canvas - it sets the foundational
    layer that all maps in your app will build upon.

    A wash starts blank: only the states you set have a look. If you leave out
    ``select`` or ``hover``, selected or hovered regions look like the others. To
    change a few colors and keep the default hover and selection looks, start
    from the default wash instead: ``default_wash.glaze(shape=...)``.

    Args:
        shape: Aesthetics for shape elements (Circle, Rect, Path, Polygon, Ellipse):
            an ``aes.ByState`` (base, select and hover), an ``aes.Shape()`` (base
            only), a ``dict`` as shorthand for the base (e.g.
            ``{"fill_color": "aliceblue"}``), or ``None``. Left out or ``None``,
            shapes get the built-in base look and no select or hover look. A wash
            does not hide shapes: to hide regions, move them to the outline's
            hidden layer (``outline.move_layer("hidden", ...)``).
        line: Aesthetics for line elements. Same value types as ``shape``.
        text: Aesthetics for text elements. Same value types as ``shape``.

    Returns:
        A ``WashResult`` whose ``input_map``, ``output_map`` and ``render_map`` use this look.

    Note:
        ``Wash()`` only knows element types (shape, line, text). Give
        group-specific aesthetics (like "coastal", "mountain") to ``input_map`` or
        ``output_map`` with ``aes=aes.ByGroup(...)``.

    Examples:
        ```pycon
        >>> from shinymap import Wash, aes, Outline
        >>> from shinymap.relative import PARENT
        >>>
        >>> # Full form with ByState for each element type
        >>> wc = Wash(
        ...     shape=aes.ByState(
        ...         base=aes.Shape(fill_color="aliceblue", stroke_color="steelblue"),
        ...         select=aes.Shape(fill_color="lightskyblue"),
        ...         hover=aes.Shape(stroke_width=PARENT.stroke_width + 2),
        ...     ),
        ...     line=aes.ByState(
        ...         base=aes.Line(stroke_color="steelblue"),
        ...         hover=aes.Line(stroke_width=PARENT.stroke_width + 1),
        ...     ),
        ...     text=aes.Text(fill_color="midnightblue"),  # base only shorthand
        ... )
        >>>
        >>> # Dict shorthand for simple base-only configuration
        >>> wc = Wash(
        ...     shape={"fill_color": "aliceblue", "stroke_color": "steelblue"},
        ...     line={"stroke_color": "steelblue"},
        ... )
        >>>
        >>> # Use the configured functions
        >>> outline = Outline.from_dict({"r1": "M 0 0 L 10 10"})
        >>> _ = wc.input_map("region", outline, mode="single")

        ```
    """
    config = WashConfig(
        shape=_normalize_to_by_state(shape, ShapeAesthetic.from_dict),
        line=_normalize_to_by_state(line, LineAesthetic.from_dict),
        text=_normalize_to_by_state(text, TextAesthetic.from_dict),
    )

    return WashResult(config)


__all__ = ["Wash", "WashResult", "WashConfig"]
