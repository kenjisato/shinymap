# 008 Shiny Express support

**Feature Branch**: `feature/008-express-support` · **Created**: 2026-12-07 ·
**Status**: Approved design (E), awaiting spec approval · **Target**: 0.5.0

Issue: #177. Investigation (seven Express apps, shiny 1.5.0):
<https://github.com/kenjisato/shinymap/issues/177#issuecomment-7471303317>.
Comparison of API candidates, with a prototype of each:
<https://github.com/kenjisato/shinymap/issues/177#issuecomment-7485818433>.
Bears on #71 (process-wide registry) and #155 (`update_map`).

## Why

Shiny Express (`from shiny.express import ...`) is the shorter way to write a Shiny
app and the one many newcomers meet first. In Express a render function places its
own output. Today `@render_map` is a `render.ui`, so it places a plain HTML output:
alone it draws nothing (no shinymap JS on the page, no sized container), and next to
`output_map(...)` it makes a second output with the same ID. The only working pattern
is `output_map(...)` plus `with ui.hold():` around `@render_map`, which nobody would
guess and which leaks one session's `output_map` settings into another (#71,
investigation app G).

`input_map` already works in Express; this feature is about output maps.

## Decision: `output_map` encloses its `@render_map` (candidate E)

In Core, `input_map` and `output_map` each declare on the UI side what kind of map
they are (outline, mode). Express keeps that shape: `output_map` is written as a `with`
block, and the `@render_map` that fills it is defined inside. A map has two roles
(input and output), and this makes it visible at the render function that it renders
an output map.

```python
from shiny.express import input
from shinymap import Map, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")

input_map("pick", JAPAN, mode="multiple")

with output_map("result", JAPAN, mode=Display(clickable=True)):

    @render_map
    def result():
        return Map(fill_color={p: "orange" for p in input.pick()})
```

Rejected (see the comparison): mode as a renderer argument (D), a renderer named
`render_output_map` (D2), mode in `Map()` (C, which puts a widget declaration into
per-render data). `ui.hold()` (H) keeps working but is not the documented way.

One deviation from Express conventions, accepted: Express containers (`ui.card`, ...)
only lay out their children, while `with output_map(...)` also hands its settings to
the one `@render_map` inside it.

## User stories

### US1: Declare an output map in Express (P1)

A teacher writes an Express app with `with output_map(id, outline, mode=...)` around
`@render_map`. The map appears there, looks and behaves as the Core app with the same
arguments, and redraws when its inputs change.

1. **Given** the app above, **when** it runs, **then** one output with ID `result` is on
   the page, drawn in `output_map`'s container (320px high by default), with no
   duplicate-ID warning.
2. **When** the user picks a prefecture in `pick`, **then** the map redraws with it
   orange; **when** the user clicks a region of `result`, **then**
   `input.result_click()` gives its ID.
3. **Given** `output_map(..., mode=Display(aes=aes.Indexed(fill_color=[...])))` and
   `Map(value=...)`, **then** each region gets the color of its value, as in Core.
4. **Given** `wc = Wash(...)` and `with wc.output_map(...)` around `@wc.render_map`,
   **then** the map has `wc`'s look. Every `output_map` argument (`aes`, `tooltips`,
   `layers`, `view_box`, `width`, `height`, `class_`, `style`) means what it means in
   Core.

### US2: No leak between sessions (P1)

1. **Given** an Express app whose `output_map` arguments differ on each run of the app
   file (the color counter of the comparison's leak test), **when** two sessions are
   open and the first re-renders, **then** each session keeps drawing with its own
   settings. This holds for the `with` form and for a `@render_map` alone (US3).

### US3: A `@render_map` alone still draws (P2)

`render_map` is a Shiny `Renderer` whose own output is `output_map(<id>)` of its wash,
so a `@render_map` with no enclosing `output_map` still draws a map: the shinymap JS is
on the page, the container has the default size, the mode is `Display()`, and the
outline comes from `Map(outline, ...)`. `@express.output_args(width=, height=, class_=,
style=)` sizes it, Shiny's documented way. This is a fallback; the docs show the
`with` form.

### US4: A picture of the rendered map (P2)

`StillLife(Map(...), map=out)` takes what an `output_map(...)` call returned and
draws the map with that call's settings, not from the process-wide registry. In
Express, `with output_map(...) as out:` binds it (`OutputMapTags.__enter__` returns
the object) and each session reads its own run; in Core, `out = output_map(...)` in
the UI. `map=` reads "reuse this output_map's settings"; it does not take the
`@render_map` function, whose name would have to leak out of the `with` block.
`map_id=` keeps today's meaning. `map=`, `map_id=` and `wash=` are exclusive.

```python
with output_map("result", JAPAN, mode=Display(clickable=True)) as out:

    @render_map
    def result():
        return picture()

@render.ui
def still():
    return ui.HTML(StillLife(picture(), map=out).to_svg(fit=True))
```

### US5: Nothing else changes (P1)

1. Every Core app (`output_map` in the UI, `@render_map` in the server) behaves as in
   0.4.0; the existing tests pass unchanged.
2. An Express app with `output_map(...)` plus `with ui.hold(): @render_map` behaves as
   today, leak included (#71 stays out of scope).

### US6: Learn it from the site (P2)

A reader finds an Express section in `docs/` with an app they can copy and run (the
app above plus a `StillLife` download), and the API reference shows `render_map` and
`output_map`'s `with` form and `StillLife(map=)`.

## Requirements

- **FR-001** `output_map(...)` returns what it returns today (a `TagList`) and can also
  be used as `with output_map(...):`. The block displays exactly one
  `@render_map` whose output ID equals the block's `id`; anything else the block
  would display (another element, a bare expression, another render function, an ID
  mismatch) or no render function raises an error that says what the block
  displays. Code that displays nothing (assignments, helper functions, reactive
  calcs and effects) may sit in the block.
- **FR-002** The `with` form places the container once and gives the enclosed
  renderer the settings of this run of the app file; the renderer draws from them, not
  from the registry.
- **FR-003** `render_map` and `Wash.render_map` are `Renderer`s (work with and without
  parentheses), with `auto_output_ui()` returning `output_map(<id>)` of their wash.
  `Tag`/`TagList` return values still pass through; `None` leaves the output empty.
- **FR-004** In Core, `@render_map` takes its settings from the `output_map` with its
  ID, as today.
- **FR-005** `StillLife(builder, map=<what output_map() returned>)` as in US4;
  `with output_map(...) as out:` binds that object. Any other `map=` value (such as
  the `@render_map` function) raises `TypeError`.
- **FR-006** Works inside an Express module (`@express.module`): the `with` form with
  namespaced IDs, clicks reported to the module's input.
- **FR-007** Works on every shiny version the package allows (`shiny>=1.4.0`), tested
  on the lower bound and the latest.
- **FR-008** A test pins the Express behavior FR-002 relies on (a render function
  defined inside a `with` block reaches that block's context manager, in the startup
  run and in each session's run), so a shiny release that changes it fails CI rather
  than silently dropping the settings.
- **FR-009** Docs (constitution VII): an Express section in `docs/` with a runnable
  example; the API reference (`docs/_quarto.yml`) covers the changed `render_map`,
  `output_map`'s `with` form and `StillLife(map=)`; CHANGELOG entry.

## Changes to `dev/SPEC.md` and `dev/PROPOSAL.md` (in the implementing PRs)

`dev/SPEC.md`:
- *Outline* example ("Output maps with dynamic rendering", the `@render_map` snippet):
  add the Express form beside the Core form.
- *Shiny for Python*: Core and Express are both supported; in Express `output_map` is
  a `with` block around `@render_map`; `render_map` is a `Renderer` and draws alone as
  a fallback.
- *Wash API*: `wc.output_map` / `wc.render_map` work in the `with` form the same way.
- *Static Analysis with StillLife*: add `map=` (takes what `output_map()` returned and
  reads its settings, no registry) next to `map_id=` (process-wide registry), and
  their exclusivity.
- *Registry* note (StillLife section): the registry is read only by Core's
  `@render_map`, the `ui.hold()` pattern and `map_id=`.

`dev/PROPOSAL.md`, *Basic API Structure* / *Output Component*: say that `output_map`
declares the output's kind (outline, mode) on the UI side, as `input_map` does for
inputs: in Core as a UI element, in Express as a `with` block that encloses the
`@render_map`. One sentence and one short Express snippet; nothing else there changes.

## Edge cases

- `with output_map("m")` without an outline: the outline comes from `Map(outline)`,
  as in Core.
- An Express app that also has a bare `output_map("m")` line and a `@render_map def m`
  outside any block: two outputs with ID `m`, Shiny's duplicate-ID warning. Documented,
  not worked around.
- An exception inside the `with` block: nothing is placed and the exception propagates
  (as Express containers do).

## Non-goals

- Fixing #71 for Core, the `ui.hold()` pattern or `map_id=`.
- #155 (`update_map` with `aes=` / `tooltips=`). This feature must not make it harder.
- Express-specific variants of `input_map` (it already works).
- Changes to the JS bundle (none expected).

## Success criteria

- **SC-001** The comparison app (input_map Multiple on `japan`, clickable output map,
  `StillLife` SVG download) in the `with` form draws, responds to clicks and downloads
  the same picture as its Core version, in an integration test.
- **SC-002** The leak test of US2 passes for the `with` form and for `@render_map`
  alone; the same test documents that the `ui.hold()` pattern still leaks.
- **SC-003** The `with` form works inside `@express.module` (FR-006), in an integration
  test.
- **SC-004** CI runs the Python tests on shiny 1.4.0 and on the latest shiny, and the
  Express tests pass on both.
- **SC-005** The guard test of FR-008 fails on a shiny where a render function defined
  inside a `with` block no longer reaches the block (checked once by breaking it on
  purpose in the test's own fixture).
- **SC-006** The existing test suite passes unchanged.

## Assumptions

- shiny 1.4.0 has `Renderer`, `auto_output_ui`, `express.output_args` and the Express
  displayhook mechanism; verified on 1.5.0, to be checked on 1.4.0 in the plan.
- In Express the app file runs once at startup (that run's HTML is every session's
  page) and once per session; `auto_output_ui()` is called only in the startup run.
- No new dependencies.
