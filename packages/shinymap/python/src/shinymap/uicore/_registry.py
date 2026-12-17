"""Where output_map()'s settings live (#71).

``output_map()`` records its settings here and ``@render_map`` / ``StillLife(map_id=)``
read them back with ``settings_for()``. Settings are scoped so one session never reads
another's:

- **Session scope**: ``output_map()`` runs under a real session (``@render.ui``, Express's
  per-session run). Stored per (root session, resolved ID) in a ``reactive.Value``, so a
  rebuilt ``output_map()`` redraws the map. Freed when the session ends.
- **Page scope**: ``output_map()`` runs with no session or a stub session (static Core UI,
  ``app_ui(request)``, Express's startup run). Stored per (resolved ID, content key). The
  key goes into the page (see ``_output_map``) and comes back as a hidden input in Shiny's
  ``init`` message. On first read a session copies the entry into its own scope.

The key is a SHA-256 of a canonical serialization of the settings and the resolved ID, so
equal settings give the same key in every worker process and across restarts (static UI's
GET and websocket may reach different workers). The client only selects among entries
that app code created for that ID; it never writes one, and its value is never decoded.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from collections import OrderedDict
from collections.abc import Mapping
from typing import Any

from shiny import reactive
from shiny.module import ResolvedId
from shiny.session import Session, get_current_session
from shiny.types import SafeException

Settings = Mapping[str, Any]

# Page entries kept per resolved ID. A session copies its entry on first read, so an
# entry only has to survive between the page's GET and its websocket's init. Only pages
# with distinct settings take separate entries. Measured (#71): 100 such pages opened
# at once all GET before any init; a cap of 64 lost 36 of them, 128 lost none. An entry
# is ~3 kB when the app loads its outline once, up to ~440 kB when it builds a world
# outline per request.
PAGE_ENTRIES_PER_ID = 256

# resolved ID -> {key: settings}, least recently used first
_page: dict[str, OrderedDict[str, Settings]] = {}


class _SessionEntries:
    """One session's settings: written by output_map(), or copied from its page."""

    def __init__(self) -> None:
        # Written by output_map() in this session. A reader that finds none leaves a
        # None here and depends on it, so a later output_map() still redraws it.
        self.written: dict[str, reactive.Value[Settings | None]] = {}
        # Page entries this session has read, kept so LRU eviction cannot reach them
        self.from_page: dict[str, Settings] = {}


# root session id -> that session's entries
_session: dict[str, _SessionEntries] = {}


def key_input_id(resolved_id: str) -> str:
    """The hidden input that carries a page entry's key (excluded from bookmarks)."""
    return f".shinymap_key_{resolved_id}"


def record(resolved_id: str, settings: Settings) -> str | None:
    """Record ``output_map()``'s settings in the current scope.

    Returns the page key to embed in the page, or None in session scope.
    """
    session = _real_session()
    if session is not None:
        _set_session_entry(session.root_scope(), resolved_id, settings)
        return None
    key = settings_key(resolved_id, settings)
    entries = _page.setdefault(resolved_id, OrderedDict())
    entries[key] = settings
    entries.move_to_end(key)
    while len(entries) > PAGE_ENTRIES_PER_ID:
        entries.popitem(last=False)
    return key


def settings_for(resolved_id: str) -> Settings | None:
    """The settings ``output_map(resolved_id)`` recorded for the caller.

    In a session: the session's own entry, else the page entry named by the key input
    (read reactively: until the key arrives this raises Shiny's silent exception, as an
    unset input does). With no session (scripts, doctests): the latest page entry.
    None when no ``output_map()`` with this ID was recorded.
    """
    session = _real_session()
    if session is None:
        latest = _page.get(resolved_id)
        return next(reversed(latest.values())) if latest else None

    root = session.root_scope()
    entries = _entries_of(root)
    written = entries.written.get(resolved_id)
    if written is None:
        written = entries.written[resolved_id] = reactive.Value(None)
    own = written()
    if own is not None:
        return own
    if resolved_id in entries.from_page:
        return entries.from_page[resolved_id]
    if resolved_id not in _page:
        return None

    input_id = key_input_id(resolved_id)
    if input_id not in root.bookmark.exclude:
        root.bookmark.exclude.append(input_id)
    key = root.input[ResolvedId(input_id)]()
    page_entries = _page[resolved_id]
    settings = page_entries.get(key)
    if settings is None:
        raise SafeException(
            f"The settings of map {resolved_id!r} are no longer on the server. Reload the page."
        )
    page_entries.move_to_end(key)
    entries.from_page[resolved_id] = settings
    return settings


def _real_session() -> Session | None:
    session = get_current_session()
    if session is None or session.is_stub_session():
        return None
    return session


def _entries_of(root: Session) -> _SessionEntries:
    entries = _session.get(root.id)
    if entries is None:
        entries = _session[root.id] = _SessionEntries()
        root_id = root.id

        def free() -> None:
            _session.pop(root_id, None)

        root.on_ended(free)
    return entries


def _set_session_entry(root: Session, resolved_id: str, settings: Settings) -> None:
    written = _entries_of(root).written
    value = written.get(resolved_id)
    if value is None:
        written[resolved_id] = reactive.Value(settings)
    else:
        value.set(settings)


def settings_key(resolved_id: str, settings: Settings) -> str:
    """SHA-256 of the canonical form of (resolved ID, settings)."""
    canonical = json.dumps(
        _canonical([resolved_id, dict(settings)]), separators=(",", ":"), ensure_ascii=False
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def _canonical(value: Any) -> Any:
    """A JSON value that depends only on ``value``'s content.

    Independent of dict insertion order, set order (PYTHONHASHSEED) and object identity.
    Every container and object is tagged with its type, so values that only print alike
    (``1`` and ``True``, ``None`` and ``MISSING``, a list and a tuple) stay distinct.
    """
    if value is None or isinstance(value, str):
        return value
    if isinstance(value, bool):
        return {"bool": value}
    if isinstance(value, int):
        return {"int": str(value)}
    if isinstance(value, float):
        return {"float": repr(value)}
    if isinstance(value, Mapping):
        items = sorted(([_canonical(k), _canonical(v)] for k, v in value.items()), key=_sort_key)
        return {"map": _type_name(value), "items": items}
    if isinstance(value, (list, tuple)):
        return {"seq": _type_name(value), "items": [_canonical(v) for v in value]}
    if isinstance(value, (set, frozenset)):
        return {"set": _type_name(value), "items": sorted(map(_canonical, value), key=_sort_key)}
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        fields = {f.name: getattr(value, f.name) for f in dataclasses.fields(value)}
        return {"obj": _type_name(value), "fields": _canonical(fields)}
    slots = [s for cls in type(value).__mro__ for s in getattr(cls, "__slots__", ())]
    if slots or hasattr(value, "__dict__"):
        if callable(value):
            raise TypeError(f"output_map() settings cannot hold a callable: {value!r}")
        state = {s: getattr(value, s) for s in slots if hasattr(value, s)}
        state.update(getattr(value, "__dict__", {}))
        return {"obj": _type_name(value), "fields": _canonical(state)}
    raise TypeError(f"output_map() settings cannot hold a {type(value).__name__}: {value!r}")


def _type_name(value: Any) -> str:
    cls = type(value)
    return f"{cls.__module__}.{cls.__qualname__}"


def _sort_key(item: Any) -> str:
    return json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _pop_page_settings(resolved_id: str) -> Settings:
    """Test helper: the latest page entry for the ID, removing all of the ID's entries."""
    entries = _page.pop(resolved_id, None)
    return next(reversed(entries.values())) if entries else {}
