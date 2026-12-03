# 004 Gallery: example apps for first-time users

Issue: #74 (the rest of it: gallery, Shinylive check, fresh-AI test). README and
`llms.txt` / `llms-full.txt` are already done (#85, #87).

## Why

Someone new to shinymap, or their AI assistant, should get from "what can I build
with this?" to a running app in five minutes. Many first-time users do not know that
shinymap is more than a map library, so the gallery leads with non-map apps.

## Goals

- A gallery of small, commented English apps, each one directory that runs on its own.
- A docs page that shows each app as a picture, its full code, and a "Try it in your
  browser" link (shinylive.io).
- The gallery reaches AI assistants: the page is part of `llms.txt` / `llms-full.txt`.
- The fresh-AI check from #74 is run and its result recorded on the issue.

## Non-goals

- The CLI command that downloads a gallery app. It is planned for later; the directory
  layout below is chosen so that it can copy one directory as is.
- Map examples. They come after #75 (bundled demo maps) lands.
- Embedding live apps in the docs page (Quarto shinylive extension): heavier pages and
  two extra docs dependencies, for little gain over a link.

## Anti-goals

- An example that does not run when copied, or whose docs copy drifts from the file.
- Examples that need anything beyond `pip install shinymap`.
- An `app.py` that does work when imported: the docs build and the tests run every
  `app.py` (`runpy`) to draw its picture, so reading data, network calls and other
  start-up work belong in `server()`.

## Approaches considered (for the docs page)

| | Picture + code + shinylive.io link | Embedded live apps | One embedded, rest as left |
|---|---|---|---|
| Docs dependencies | `shinylive` (Python) | Quarto extension + `shinylive` | as embedded |
| Page weight | light | Pyodide loads per app | one Pyodide load |
| In `llms-full.txt` | plain code blocks | unverified | mixed |

Chosen: picture + code + link.

## Decisions

- **Shinylive works** (spike, 2026-12-03): the seat picker ran in Shinylive with
  shinymap 0.3.0 from PyPI and with a 0.4.0.dev0 wheel; clicks reached the server and
  `max_selection` held. shinylive.io installs the latest PyPI release, so a link to an
  example that uses 0.4.0 API works only after 0.4.0 is released. The gallery ships
  with 0.4.0, so this is acceptable.
- **Layout**: `packages/shinymap/python/examples/gallery/<name>/` with `app.py` and
  `requirements.txt` (`shinymap`), plus an outline JSON only when the app reads one.
  Names describe the app (`seat-picker`, not `demo-1`): readable as a future CLI
  argument, and the docs page sets the order. The existing
  `gallery/seat_picker.py` moves to `gallery/seat-picker/app.py`; the README link to
  the gallery directory stays valid.
- **Apps** (each shows a different use):

  | Name | What it shows |
  |---|---|
  | `seat-picker` | `Multiple(max_selection=4)`, used like a checkbox group (exists) |
  | `color-wheel` | 12 circles at `hsl(30*i, 100%, 50%)`, `Single`, used like radio buttons; hover and selection never change a circle's color (selection adds an outline in its own color); shows the chosen color |
  | `floor-plan` | rooms step through free → in use → cleaning with `Cycle`; a table of states |
  | `flowchart` | one clickable `output_map` (`Display(clickable=True)`): Next/Back buttons move the current step and `@render_map` colors steps done / current / upcoming with `Map(fill_color=...)`; clicking a step shows its description |

  The flowchart is the gallery's one output example, so it does not repeat
  `color-wheel` (Claude's call, 2026-12-03).

- **Docs page**: `docs/gallery.qmd`, in the navbar, and added to the guide pages that
  `docs/_llms.py` writes into `llms.txt` / `llms-full.txt`. Each app's code is read
  from its file, not copied. The page is written by the pre-render script
  `docs/_gallery.py` and is not in git: Quarto resolves `{{< include >}}` before
  pre-render scripts run, so a tracked page including generated parts failed on a
  clean build. `quarto render` and `quarto preview` of the site run the script first;
  rendering `gallery.qmd` alone on a clean checkout does not (chosen 2026-12-03 over a
  Jupyter cell, which would add a docs dependency, and over committing the generated
  page, which would need a freshness check).
- **Pictures**: drawn at docs build (pre-render, alongside `docs/_figures.py`) with
  shinymap itself. `StillLife` cannot draw an `input_map` yet, so each `app.py` keeps
  its outline in a module-level variable and the build draws it with a chosen value
  (e.g. some seats selected). An app with its own `aes` exposes that too, so the
  picture matches the app.
- **Try-it links**: generated at docs build with `shinylive url encode` from the app
  directory. `shinylive` is added to the docs dependencies (approved 2026-12-03).
- **Tests**: every gallery `app.py` is imported in `tests/test_examples.py` (as the
  other examples are), so a broken example fails CI. The test today globs
  `gallery/*.py`; it changes to `gallery/*/app.py`, run from the app's directory so an
  app can read its outline JSON.
- **llms**: `docs/_llms.py` takes guide pages only from `vignettes/index.qmd` links, so
  it changes to include `gallery`.
- **Docs rebuild**: `.github/workflows/docs.yml` adds
  `packages/shinymap/python/examples/gallery/**` to its paths, so editing an app
  republishes the page.

## Left to the builder

- Shapes and coordinates of the color wheel, floor plan and flowchart; the text in
  them; which value each picture shows.
- Whether pictures and links are generated in `_figures.py` or a sibling pre-render
  script.
- How the fresh-AI check is run (a subagent given only README + `llms.txt`, asked for a
  seat picker; then for app ideas from a sample dataset with `llms-full.txt`), as long
  as the prompt and outcome are recorded on #74.

## Acceptance

- `shiny run` works for each `gallery/<name>/app.py` from a fresh directory with only
  `pip install -r requirements.txt` (against the dev wheel until 0.4.0 is out).
- `make docs` builds the Gallery page with a picture, code and link per app, and the
  page appears in `llms.txt` and `llms-full.txt`.
- Each link opens the app on shinylive.io (checked after 0.4.0 for apps that need it).
- `make test` passes, including the gallery imports.
