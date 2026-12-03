# Tasks: 004 Gallery

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Each task is one `task/T00N-…`
branch and one PR into `feature/004-gallery`. Gates before review: `make lint-python`,
`make format-python`, `make test` (and `make docs` for T002–T005).

Paths: `examples/` = `packages/shinymap/python/examples/`,
`tests/` = `packages/shinymap/python/tests/`.

**As built** (differences from the steps below; the code is authoritative):
- Integration tests use the existing `shiny_app` fixture (indirect parametrize), not a
  new `gallery_app` fixture, and click regions by drawing order.
- `docs/_gallery.py` writes the whole `gallery.qmd` (see plan.md); there are no include
  lines or `_gallery/` fragments. `PICTURES` maps a name to a function returning a
  `StillLife`, and its order is the page order. Source links follow the build branch.
- Added `test_gallery_app_has_no_browser_errors` for every app (T005).
- T003's color wheel was redesigned on review (2026-12-03): 12 circles in a ring at
  `hsl(30*i, 100%, 50%)`, no hover effect, the chosen circle grows by an outline in its
  own color, so no state changes a hue. The test clicks `circle`, not `path`.

---

## T001 Gallery apps as directories

**Files:** move `examples/gallery/seat_picker.py` → `examples/gallery/seat-picker/app.py`
(docstring `Run:` line becomes `shiny run app.py`); create
`examples/gallery/seat-picker/requirements.txt`; modify `tests/test_examples.py:145-153`,
`tests/conftest.py`; create `tests/test_gallery.py`; modify `.github/workflows/docs.yml`.

**Produces:** fixture `gallery_app(name: str) -> Page` in `tests/conftest.py`, a
factory fixture that starts `shiny run app.py --port <free>` with `cwd` = the app
directory and returns the loaded Playwright page (same wait as `shiny_app_basic`);
later tasks add tests that use it.

- [X] Test: in `test_examples.py`, replace `test_gallery_app_loads` with one
  parametrized over `sorted((EXAMPLES_DIR / "gallery").glob("*/app.py"))`,
  `ids=lambda p: p.parent.name`. For each: `runpy.run_path(str(path))` with the cwd set
  to `path.parent` (`monkeypatch.chdir`) has `"app"`; `path.parent / "requirements.txt"`
  exists and its non-empty lines include `"shinymap"`. Also assert the parametrize
  list is not empty, so a wrong glob cannot pass with zero apps.
- [X] Run `uv run pytest tests/test_examples.py -k gallery`: fails (no `*/app.py` yet).
- [X] Move the file, add `requirements.txt`. Rerun: passes.
- [X] Add `gallery_app` to `conftest.py`. In `tests/test_gallery.py`
  (`@pytest.mark.integration`): `test_seat_picker_caps_at_four`: click the paths of
  A1–A5; `#chosen` reads `Selected: A1, A2, A3, A4`.
- [X] Run `uv run pytest tests/test_gallery.py`: passes.
- [X] `docs.yml` `on.push.paths` (and `pull_request` if it has one) gains
  `'packages/shinymap/python/examples/gallery/**'`.
- [X] Commit `refactor: gallery apps are directories with requirements.txt`.

## T002 Docs Gallery page

**Files:** root `pyproject.toml` + `uv.lock` (`uv add --dev 'shinylive>=0.8.13'` at the
repo root); create `docs/_gallery.py`, `docs/gallery.qmd`; modify `docs/_quarto.yml`,
`docs/_llms.py`, `.gitignore`.

**Consumes:** `examples/gallery/<name>/` from T001.

**Produces:** in `docs/_gallery.py`, a dict `PICTURES: dict[str, Callable[[dict], Map]]`
mapping app name → function that takes the app's globals (from `runpy.run_path`) and
returns the `Map(...)` to draw; the function draws it with
`StillLife(m, wash=<app's wash if it defines one, else default_wash>)`. T003–T005 each
add one entry and one include line in `gallery.qmd`.

- [X] `docs/_gallery.py` `main()`: read the app names from the
  `{{< include _gallery/<name>.qmd >}}` lines of `gallery.qmd` (that file sets the
  order); for each name: run `app.py` with cwd = its directory; write
  `images/generated/gallery-<name>.svg`; compute
  `shinylive.url_encode(app_dir / "app.py", files=[other files in app_dir], mode="editor")`;
  write `_gallery/<name>.qmd` holding: `## <title from the docstring's first line>`,
  the rest of the docstring's summary, the picture, a "Try it in your browser" link,
  and the full `app.py` in a ```` ```python ```` block. A name in `gallery.qmd` with no
  `PICTURES` entry raises `SystemExit` naming the app (Review Focus 5).
- [X] `seat-picker` entry: `Map(g["seats"], value={"B4": 1, "B5": 1})`; check
  `Map(..., value=...)` is accepted by `StillLife` with a wash, else use
  `default_wash.build(outline, value=...)` as `_figures.py` does.
- [X] `gallery.qmd`: title "Gallery", two sentences (non-map uses first; maps come with
  the demo maps; each app is one directory you can copy), then the include line for
  `seat-picker`.
- [X] `_quarto.yml`: `pre-render: [_figures.py, _gallery.py]`; navbar left gains
  `Gallery` → `gallery.qmd` after "Get Started". `.gitignore`: `docs/_gallery/`.
- [X] `_llms.py`: `guide` gains `"gallery"` after the vignettes.
- [X] Verify: `make docs` succeeds; `docs/_site/gallery.html` shows the picture, link
  and code; `grep -c "Seat picker" docs/_site/llms-full.txt` ≥ 1 and `llms.txt` lists
  the Gallery page; `uv run python -c` with `shinylive.url_decode(<link>)` lists
  `requirements.txt` containing `shinymap` (Review Focus 4).
- [X] Verify the guard: temporarily add an include for a name not in `PICTURES`;
  `make docs` stops with that name. Revert.
- [X] Commit `docs: Gallery page with picture, code and shinylive link per app`.

## T003 color-wheel

**Files:** create `examples/gallery/color-wheel/{app.py,requirements.txt}`; modify
`docs/_gallery.py` (`PICTURES`), `docs/gallery.qmd`, `tests/test_gallery.py`.

App: 12 wedges (paths), IDs are color names, `input_map("color", wheel, mode="single")`
with an `aes` that fills each wedge with its own color (module-level `wheel` and
`wheel_aes`); a text output `#chosen` and a swatch showing the chosen color.

- [X] Test `test_color_wheel_starts_empty_then_picks`: on load `#chosen` contains
  `none` (Review Focus 3); click one wedge → `#chosen` contains that wedge's ID.
- [X] Run: fails. Write the app. Run: passes. Import test from T001 passes too.
- [X] `PICTURES` entry (one wedge selected) and include line; `make docs` shows it.
- [X] Commit `docs: color-wheel gallery app`.

## T004 floor-plan

**Files:** create `examples/gallery/floor-plan/{app.py,requirements.txt}`; modify
`docs/_gallery.py`, `docs/gallery.qmd`, `tests/test_gallery.py`.

App: 6–8 rooms as rects/paths with labels; `input_map("rooms", plan,
mode=Cycle(n=3))` with an `aes` per state (free / in use / cleaning); a table
`#status` of every room and its state name.

- [X] Test `test_floor_plan_lists_all_rooms_and_cycles`: on load `#status` has one row
  per room, all "free" (Review Focus 2); click one room once → "in use", twice →
  "cleaning", three times → "free".
- [X] Run: fails. Write the app (check `Cycle`'s signature and per-state aes in
  `docs/vignettes/modes.qmd` / the API reference before writing). Run: passes.
- [X] `PICTURES` entry (rooms in mixed states) and include line; `make docs` shows it.
- [X] Commit `docs: floor-plan gallery app`.

## T005 flowchart

**Files:** create `examples/gallery/flowchart/{app.py,requirements.txt}`; modify
`docs/_gallery.py`, `docs/gallery.qmd`, `tests/test_gallery.py`.

App: 5 step boxes with arrows; `output_map("chart", chart,
mode=Display(clickable=True))`; buttons `#back` / `#next` move a `reactive.value`
step index; `@render_map` returns `Map(fill_color=...)` coloring steps done / current /
upcoming; clicking a step (`input.chart_click()`, see
`examples/app_output_clickable.py`) shows that step's description in `#about`.

- [X] Test `test_flowchart_steps_stay_in_range`: click `#back` on load → still step 1
  (no error in `#about`/page); click `#next` past the last step → stays on the last
  (Review Focus 1). Test `test_flowchart_click_shows_description`: click a step box →
  `#about` shows its text.
- [X] Run: fails. Write the app. Run: passes.
- [X] `PICTURES` entry: the same `Map(fill_color=...)` the app renders at step 3. Keep
  the coloring in one module-level function of the app (e.g.
  `step_colors(current: int) -> dict[str, str]`) so the picture reuses it.
- [X] Commit `docs: flowchart gallery app`.

## T006 Checks

No code unless a check fails.

- [X] Fresh-AI check 1: a subagent given only `README.md` and the built `llms.txt`
  (no repo access) writes a seat picker; run it with the dev wheel. Record prompt,
  answer and outcome on #74.
- [X] Fresh-AI check 2: a subagent given only `llms-full.txt` and a small sample CSV
  suggests app ideas and writes the one it picks; run it. Record on #74.
- [X] Shinylive with the dev wheel, all four apps (export as in the spike); record on #74.
  The shinylive.io links themselves are checked after 0.4.0 is on PyPI.
- [X] File issues for anything the checks reveal; link them from #74.
