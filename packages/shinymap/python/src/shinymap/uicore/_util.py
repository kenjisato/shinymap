"""UI utility functions for shinymap components."""

from __future__ import annotations

import numbers
import sys
import warnings
from collections.abc import Callable, Iterable, Mapping, MutableMapping
from typing import Any

from htmltools import HTMLDependency

from .. import __version__
from ..aes._core import ByGroup
from ..types import OutlineMap


def _dependency() -> HTMLDependency:
    """Get the shinymap HTML dependency (JS bundle)."""
    return HTMLDependency(
        name="shinymap",
        version=__version__,
        source={"package": "shinymap", "subdir": "www"},
        script=[{"src": "shinymap.global.js"}, {"src": "shinymap-shiny.js"}],
    )


def _merge_styles(
    width: str | None, height: str | None, style: MutableMapping[str, str] | None
) -> MutableMapping[str, str]:
    """Merge width/height with style dict."""
    merged: MutableMapping[str, str] = {} if style is None else dict(style)
    if width is not None:
        merged.setdefault("width", width)
    if height is not None:
        merged.setdefault("height", height)
    return merged


def _class_names(base: str, extra: str | None) -> str:
    """Combine CSS class names."""
    return f"{base} {extra}" if extra else base


def _normalize_outline(outline: OutlineMap) -> Mapping[str, list[dict[str, Any]]]:
    """Normalize outline to Element list format for JavaScript.

    Converts outline regions to a consistent list-of-dicts format.
    JavaScript (shinymap-shiny.js) handles snake_case to camelCase conversion.
    """
    result: dict[str, list[dict[str, Any]]] = {}
    for region_id, value in outline.items():
        if isinstance(value, str):
            result[region_id] = [{"type": "path", "d": value}]
        elif isinstance(value, list):
            elements: list[dict[str, Any]] = []
            for item in value:
                if isinstance(item, str):
                    elements.append({"type": "path", "d": item})
                elif hasattr(item, "to_dict"):
                    elements.append(item.to_dict())
                elif isinstance(item, dict):
                    elements.append(item)
            result[region_id] = elements
        elif hasattr(value, "to_dict"):
            result[region_id] = [value.to_dict()]
        elif isinstance(value, dict):
            result[region_id] = [value]
    return result


def _strip_none(data: dict[str, Any]) -> dict[str, Any]:
    """Remove None values from dict."""
    return {k: v for k, v in data.items() if v is not None}


def _validate_value(
    value: Mapping[str, Any] | None,
    param_name: str = "value",
) -> dict[str, int] | None:
    """Check a value map and return it with plain ``int`` values.

    Accepts any integer-like value (``numbers.Integral``: ``int``, ``bool``,
    numpy integers from pandas, ...) and converts it to ``int`` so the payload
    is JSON-serializable. Rejects non-integers and negative values.

    Args:
        value: The value map to validate (or None)
        param_name: Name of the parameter for error messages

    Returns:
        A new dict with ``int`` values, or None.

    Raises:
        ValueError: If any value is negative or not an integer
    """
    if value is None:
        return None

    result: dict[str, int] = {}
    for region_id, count in value.items():
        if not isinstance(count, numbers.Integral):
            raise ValueError(
                f"{param_name}[{region_id!r}] must be an integer, "
                f"got {type(count).__name__}: {count!r}"
            )
        if count < 0:
            raise ValueError(f"{param_name}[{region_id!r}] must be non-negative, got {count}")
        result[region_id] = int(count)
    return result


# Names the app gives to the map (#169): unknown ones raise when fixed at startup
# (input_map / output_map), and warn when they arrive with each draw (Map()).

_LAYER_NAMES = ("underlay", "overlay", "annotation", "hidden")
_AES_TYPE_KEYS = frozenset({"__all", "__shape", "__line", "__text"})
_MAX_LISTED = 5
_TRIM_HINT = (
    "To pass only the map's regions: {k: v for k, v in data.items() if k in outline.regions}"
)

# A check: (argument as the user wrote it, what the names should be, the names)
_Check = tuple[str, str, Iterable[str]]


def _name_checks(
    *,
    value: Mapping[str, Any] | None = None,
    tooltips: Mapping[str, Any] | None = None,
    fill_color: Mapping[str, Any] | None = None,
    aes: Any = None,
    layers: Mapping[str, Any] | None = None,
    mode: Any = None,
    arg: Callable[[str], str] = lambda s: s,
) -> list[_Check]:
    """The names to check, with the argument each comes from.

    ``arg`` turns an argument such as ``"tooltips="`` into how the user wrote
    it, e.g. ``"Map(tooltips=)"``.
    """
    checks: list[_Check] = []
    for name, mapping in (("value", value), ("tooltips", tooltips), ("fill_color", fill_color)):
        if mapping:
            checks.append((arg(f"{name}="), "region", mapping.keys()))
    if isinstance(aes, ByGroup):
        # fill_color= is layered into the aes: its names are checked once, above
        keys = [k for k in aes.keys() if not fill_color or k not in fill_color]
        checks.append((arg("aes="), "region or group", keys))
    if layers:
        from ..outline._outline import reject_plural_layer_keys

        # The plural keys from before 0.3 keep their own error, naming the fix
        reject_plural_layer_keys(layers, "layers=")
        checks.append((arg("layers="), "layer", layers.keys()))
        for layer, members in layers.items():
            if layer in _LAYER_NAMES and members:
                checks.append((arg(f'layers={{"{layer}": ...}}'), "region or group", members))
    if mode is not None and not isinstance(mode, str):
        mode_name = type(mode).__name__
        selected = getattr(mode, "selected", None)
        if isinstance(selected, str):
            selected = [selected]
        if selected:
            checks.append((f"{mode_name}(selected=)", "region", selected))
        if isinstance(getattr(mode, "aes", None), ByGroup):
            checks.append((f"{mode_name}(aes=)", "region or group", mode.aes.keys()))
    return checks


def _unknown_name_problems(outline: Any, checks: list[_Check], *, at_draw: bool) -> list[str]:
    """One sentence per argument that names what the map does not have."""
    regions = outline.regions
    groups = outline.groups()
    problems: list[str] = []
    for label, kind, names in checks:
        if kind == "layer":
            unknown = [n for n in names if n not in _LAYER_NAMES]
        elif kind == "region":
            unknown = [n for n in names if n not in regions]
        else:
            unknown = [
                n for n in names if n not in regions and n not in groups and n not in _AES_TYPE_KEYS
            ]
        unknown = list(dict.fromkeys(unknown))
        if not unknown:
            continue
        one = len(unknown) == 1
        listed = ", ".join(repr(n) for n in unknown[:_MAX_LISTED])
        if len(unknown) > _MAX_LISTED:
            listed += f" and {len(unknown) - _MAX_LISTED} more"
        if kind == "layer":
            what = (
                "a layer that shinymap does not have"
                if one
                else "layers that shinymap does not have"
            )
        else:
            noun = kind if one else kind.replace("region", "regions").replace("group", "groups")
            what = f"a {noun} that is not in the map" if one else f"{noun} that are not in the map"
        sentence = f"{label} names {what}: {listed}."
        if at_draw:
            sentence += " The map ignores it." if one else " The map ignores them."
        if kind == "layer":
            sentence += " The layers are underlay, overlay, annotation and hidden."
        elif kind == "region" and at_draw:
            sentence += f" {_TRIM_HINT}"
        elif kind == "region":
            sentence += " See outline.regions for the region IDs."
        else:
            sentence += (
                " See outline.regions for the region IDs and outline.groups() for the group names."
            )
        problems.append(sentence)
    return problems


def _raise_unknown_names(outline: Any, where: str, checks: list[_Check]) -> None:
    """Raise ValueError if names fixed at startup are not in the map."""
    problems = _unknown_name_problems(outline, checks, at_draw=False)
    if problems:
        raise ValueError("\n".join(f"{where}: {p}" for p in problems))


def _warn_unknown_names(
    outline: Any,
    where: str,
    checks: list[_Check],
    *,
    stacklevel: int = 3,
    caller: _Caller | None = None,
) -> None:
    """Warn if names given at draw time are not in the map; the map still draws."""
    problems = _unknown_name_problems(outline, checks, at_draw=True)
    if problems:
        message = "\n".join(f"{where}: {p}" for p in problems)
        if caller is not None:
            caller.warn(message)
        else:
            warnings.warn(message, UserWarning, stacklevel=stacklevel)


class _Caller:
    """Where app code called a function whose warnings come later (``update_map``)."""

    def __init__(self, depth: int = 2) -> None:
        frame = sys._getframe(depth)
        self.filename = frame.f_code.co_filename
        self.lineno = frame.f_lineno
        self.module_globals = frame.f_globals

    def warn(self, message: str) -> None:
        """Warn as ``warnings.warn`` would have at the call."""
        warnings.warn_explicit(
            message,
            UserWarning,
            self.filename,
            self.lineno,
            module=self.module_globals.get("__name__"),
            registry=self.module_globals.setdefault("__warningregistry__", {}),
            module_globals=self.module_globals,
        )


def _check_map_names(
    builder: Any,
    static: Mapping[str, Any],
    outline: Any,
    *,
    map_id: str | None,
    drawn_by: str,
    stacklevel: int = 4,
) -> None:
    """Check the names a drawn ``Map()`` gives, in ``@render_map`` and ``StillLife`` (#169).

    Names from an ``output_map()`` given no outline are fixed at startup but
    meet the outline only now: they raise. ``Map()``'s own names arrive with each
    draw: they warn, and the map ignores them. ``drawn_by`` names the drawer in
    the warning, e.g. ``'@render_map "pop"'``.
    """
    if map_id is not None and static and "outline" not in static:
        _raise_unknown_names(
            outline,
            f'output_map("{map_id}")',
            _name_checks(
                tooltips=static.get("tooltips"),
                aes=static.get("user_aes"),
                layers=static.get("layers"),
                mode=static.get("mode"),
            ),
        )
    _warn_unknown_names(
        outline,
        drawn_by,
        _name_checks(
            value=builder._value,
            tooltips=builder._tooltips,
            fill_color=builder._fill_color,
            aes=builder._aes,
            layers=builder._layers,
            arg=lambda s: f"Map({s})",
        ),
        stacklevel=stacklevel,
    )
