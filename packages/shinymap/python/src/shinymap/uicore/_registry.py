"""Where output_map()'s and input_map()'s settings live (#71, #155).

``output_map()`` and ``input_map()`` record their settings here. ``@render_map`` /
``StillLife(map_id=)`` read an output map's back with ``settings_for()``, and
``update_map()`` an input map's. Settings are scoped so one session never reads
another's:

- **Session scope**: the map is built under a real session (``@render.ui``, Express's
  per-session run). Stored per (root session, resolved ID) in a ``reactive.value``, so a
  rebuilt map is drawn from its new settings. Freed when the session ends.
- **Page scope**: the map is built with no session or a stub session (static Core UI,
  ``app_ui(request)``, Express's startup run). Stored per (resolved ID, content key). The
  key goes into the page (see ``_output_map``) and comes back as a hidden input in Shiny's
  ``init`` message. On first read a session copies the entry into its own scope.

The key is a SHA-256 of the settings and the resolved ID as JSON, with objects written as
their type and state, dicts in their order (order can change the drawing) and sets sorted.
Equal settings give the same key in every worker process and across restarts (static UI's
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
from shiny.input_handler import input_handlers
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
    """One session's settings: written by a map built in it, or copied from its page."""

    def __init__(self) -> None:
        # Written by a map built in this session. A reader that finds none leaves a
        # None here and depends on it, so a later output_map() still redraws it.
        self.written: dict[str, reactive.value[Settings | None]] = {}
        # Page entries this session has read, kept so LRU eviction cannot reach them
        self.from_page: dict[str, Settings] = {}
        # What update_map() changed since (e.g. an input_map's outline, #155)
        self.updated: dict[str, dict[str, Any]] = {}


# root session id -> that session's entries
_session: dict[str, _SessionEntries] = {}


def key_input_id(resolved_id: str) -> str:
    """The hidden input that carries a page entry's key (excluded from bookmarks)."""
    return f".shinymap_key_{resolved_id}"


def _page_key(value: Any, name: ResolvedId, session: Session) -> Any:
    """Keep each page key out of bookmarks as it arrives, read or not."""
    if name not in session.bookmark.exclude:
        session.bookmark.exclude.append(name)
    return value


input_handlers.add("shinymap.pageKey")(_page_key)


def record(resolved_id: str, settings: Settings) -> str | None:
    """Record ``output_map()``'s or ``input_map()``'s settings in the current scope.

    Returns the page key to embed in the page, or None in session scope.
    """
    session = _real_session()
    if session is not None:
        root = session.root_scope()
        _set_session_entry(root, resolved_id, settings)
        # A rebuilt map starts from its own settings again
        _entries_of(root).updated.pop(resolved_id, None)
        return None
    key = settings_key(resolved_id, settings)
    entries = _page.setdefault(resolved_id, OrderedDict())
    entries[key] = settings
    entries.move_to_end(key)
    while len(entries) > PAGE_ENTRIES_PER_ID:
        entries.popitem(last=False)
    return key


def update(session: Session, resolved_id: str, changes: Mapping[str, Any]) -> None:
    """Record what ``update_map()`` changed, for this session only.

    ``settings_for()`` returns the recorded settings with these changes over them,
    until the map is recorded again (rebuilt in ``@render.ui``).
    """
    updated = _entries_of(session.root_scope()).updated
    updated[resolved_id] = {**updated.get(resolved_id, {}), **changes}


def settings_for(resolved_id: str, session: Session | None = None) -> Settings | None:
    """The settings ``output_map()`` or ``input_map()`` recorded for the caller.

    In a session (``session``, else the current one): the session's own entry, else the
    page entry named by the key input (read reactively: until the key arrives this raises
    Shiny's silent exception, as an unset input does). With no session (scripts,
    doctests): the latest page entry. None when no map with this ID was recorded.
    """
    if session is None:
        session = _real_session()
    elif session.is_stub_session():
        session = None
    if session is None:
        latest = _page.get(resolved_id)
        return next(reversed(latest.values())) if latest else None

    root = session.root_scope()
    settings = _session_settings(root, resolved_id)
    changes = _entries_of(root).updated.get(resolved_id)
    if settings is not None and changes:
        return {**settings, **changes}
    return settings


def _session_settings(root: Session, resolved_id: str) -> Settings | None:
    """The settings recorded for a session: its own entry, else its page's."""
    entries = _entries_of(root)
    written = entries.written.get(resolved_id)
    if written is None:
        written = entries.written[resolved_id] = reactive.value(None)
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
        written[resolved_id] = reactive.value(settings)
    else:
        value.set(settings)


def settings_key(resolved_id: str, settings: Settings) -> str:
    """SHA-256 of (resolved ID, settings) as JSON: objects as [type, state], dicts in order.

    Dict order is kept because it can change the drawing (``ByGroup`` order decides which
    group wins where groups overlap; region order is paint order). Sets are sorted, so
    the key does not depend on PYTHONHASHSEED.
    """
    data = json.dumps([resolved_id, dict(settings)], default=_state, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def _state(obj: Any) -> Any:
    """``json.dumps`` hook: what a value that JSON has no type for contributes to the key."""
    if isinstance(obj, (set, frozenset)):
        return sorted(obj, key=_json)
    if callable(obj):
        raise TypeError(f"A map's settings cannot hold a callable: {obj!r}")
    if getattr(obj, "ndim", 0):
        # An array's repr leaves out the middle of a large one
        raise TypeError(
            f"A map's settings cannot hold a {type(obj).__name__}; give a tuple or list."
        )
    if dataclasses.is_dataclass(obj):
        state = {f.name: getattr(obj, f.name) for f in dataclasses.fields(obj)}
    else:
        slots = [s for c in type(obj).__mro__ for s in getattr(c, "__slots__", ())]
        if not slots and not hasattr(obj, "__dict__"):
            # A value type with no Python-level state (a NumPy number, a date): its repr
            # names its value, unless it names the object's address
            text = repr(obj)
            if " at 0x" in text:
                raise TypeError(f"A map's settings cannot hold a {type(obj).__name__}: {text}")
            return [f"{type(obj).__module__}.{type(obj).__qualname__}", text]
        state = {s: getattr(obj, s) for s in slots if hasattr(obj, s)}
        state.update(getattr(obj, "__dict__", {}))
    return [f"{type(obj).__module__}.{type(obj).__qualname__}", state]


def _json(value: Any) -> str:
    """Sort key for set members, which may be of mixed types."""
    return json.dumps(value, default=_state, separators=(",", ":"))


def _pop_page_settings(resolved_id: str) -> Settings:
    """Test helper: the latest page entry for the ID, removing all of the ID's entries."""
    entries = _page.pop(resolved_id, None)
    return next(reversed(entries.values())) if entries else {}
