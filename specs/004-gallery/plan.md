# Gallery Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Tasks are in [tasks.md](tasks.md).

**Goal:** A gallery of four self-contained non-map apps and a docs Gallery page
(picture + full code + shinylive.io link per app) that also reaches `llms-full.txt`.

**Architecture:** Each app is a directory `examples/gallery/<name>/` that runs on its
own. A Quarto pre-render script `docs/_gallery.py` loads each `app.py` with `runpy`,
draws its picture with `StillLife`, encodes its directory with `shinylive.url_encode`,
and writes the whole page `docs/gallery.qmd` (git-ignored), in the order of its
`PICTURES` dict. The page is generated rather than built from `{{< include >}}`
fragments because Quarto resolves includes before pre-render scripts run, so a clean
build failed; a page that a pre-render script creates is rendered in the same run.

**Tech Stack:** Shiny for Python, shinymap, Quarto (pre-render),
`shinylive` (Python package, docs dependency only).

**Spec:** [spec.md](spec.md)

## Global Constraints

- App directory: `packages/shinymap/python/examples/gallery/<name>/` with `app.py`,
  `requirements.txt` (one line: `shinymap`), and an outline JSON only if the app reads one.
- Names: `seat-picker`, `color-wheel`, `floor-plan`, `flowchart`.
- Apps: single file, English comments, module docstring first (what it shows, `Run:` line),
  nothing beyond `pip install shinymap`. Same style as the current `seat_picker.py`.
- Each `app.py` keeps its outline (and its `aes`, if it sets one) in module-level
  variables, so `docs/_gallery.py` can draw the picture.
- `shinylive` goes in the root `pyproject.toml` `[dependency-groups] dev` (docs tooling
  lives there), floor `>=0.8.13` (the version the spike used).
- Generated files are git-ignored: pictures in `docs/images/generated/gallery-<name>.svg`,
  the page `docs/gallery.qmd`.
- Docs examples use only public API. No new runtime dependency of shinymap.

## Review Focus

1. Flowchart Back on the first step / Next on the last step: the step stays in range,
   no error. (Test in T005.)
2. Floor plan before any click: the table lists every room as "free", not an empty
   table. (Test in T004.)
3. Color wheel before any click: the output reads "none", no exception from `None`.
   (Test in T003.)
4. The shinylive.io link must carry `requirements.txt`, or shinylive.io cannot install
   shinymap. (Check in T002: decode the URL with `shinylive.url_decode` and find
   `requirements.txt` with `shinymap`.)
5. An app directory under `gallery/` with no `PICTURES` entry in `_gallery.py`: the docs
   build must fail with the app's name, not publish a page without it. (T002.)

## Files

| File | Change | Task |
|---|---|---|
| `examples/gallery/seat_picker.py` → `examples/gallery/seat-picker/app.py` | move; add `requirements.txt` | T001 |
| `packages/shinymap/python/tests/test_examples.py:145-153` | glob `gallery/*/app.py`; run with cwd = app dir; check `requirements.txt` | T001 |
| `.github/workflows/docs.yml:6-10` | add `packages/shinymap/python/examples/gallery/**` | T001 |
| `pyproject.toml` (root) | add `shinylive>=0.8.13` to dev group; `uv.lock` | T002 |
| `docs/_gallery.py` | new pre-render script; writes `docs/gallery.qmd` | T002 |
| `docs/_quarto.yml` | pre-render list, navbar "Gallery" | T002 |
| `docs/_llms.py` | guide pages include `gallery` | T002 |
| `.gitignore` | `docs/gallery.qmd` | T002 |
| `examples/gallery/{color-wheel,floor-plan,flowchart}/` | new apps | T003–T005 |

`examples/` above is `packages/shinymap/python/examples/`.
