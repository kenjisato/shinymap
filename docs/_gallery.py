"""Write the Gallery page, gallery.qmd (Quarto pre-render script).

For each app in `../packages/shinymap/python/examples/gallery/<name>/`, in the order
of PICTURES, this draws a picture with shinymap itself
(`images/generated/gallery-<name>.svg`) and adds a section: title and summary from
the app's docstring, the picture, a shinylive.io link and the full `app.py`. Both
outputs are git-ignored. The page is generated, not included, because Quarto
resolves `{{< include >}}` before pre-render scripts run. So render the whole site
(`quarto render`, `quarto preview`), not `gallery.qmd` alone, on a clean checkout.

This runs every app.py to draw its picture: an app must do no work when imported
(read data, call the network) outside `server()`. See specs/004-gallery/spec.md.
"""

import ast
import os
import re
import runpy
from collections.abc import Callable
from pathlib import Path

import shinylive

from shinymap import Map, StillLife, default_wash

DOCS = Path(__file__).parent
GALLERY = DOCS.parent / "packages" / "shinymap" / "python" / "examples" / "gallery"
IMAGES = DOCS / "images" / "generated"
PAGE = DOCS / "gallery.qmd"
# Source links follow the branch the site is built from (the dev site deploys from dev)
BRANCH = "dev" if os.environ.get("GITHUB_REF_NAME") == "dev" else "main"

INTRO = """\
---
title: "Gallery"
description: "Small shinymap apps to copy: each is one directory with app.py and requirements.txt."
---

shinymap works with any shapes, not only maps: seats, a color wheel, a floor plan, a
flowchart. Each app below is one directory with `app.py` and `requirements.txt`. Copy
it, run `pip install -r requirements.txt` and `shiny run app.py`, or try it in your
browser. The last apps use the sample maps that come with shinymap.
"""

# App name -> picture, from the app's module globals, in page order. Input maps
# cannot be drawn from input_map() yet, so each picture builds the look with a
# chosen value.
PICTURES: dict[str, Callable[[dict], StillLife]] = {
    "seat-picker": lambda g: StillLife(
        default_wash.build(g["seats"], value={"B4": 1, "B5": 1})
    ),
    "color-wheel": lambda g: StillLife(
        default_wash.build(g["wheel"], aes=g["wheel_aes"], value={"blue": 1})
    ),
    "floor-plan": lambda g: StillLife(
        default_wash.build(
            g["plan"],
            mode=g["mode"],
            aes=g["labels_aes"],
            value={"office_a": 1, "meeting": 1, "kitchen": 2},
        )
    ),
    # The output_map's own look, colored as @render_map does at step 3
    "flowchart": lambda g: StillLife(
        Map(fill_color=g["step_colors"](2)), map_id="chart"
    ),
    "park-finder": lambda g: StillLife(
        default_wash.build(g["states"], value={"CA": 1, "UT": 1})
    ),
    # The output_map's own look, colored as @render_map does
    "prefecture-population": lambda g: StillLife(
        Map(fill_color=g["colors"]), map_id="pop_map"
    ),
}


def load(app_dir: Path) -> dict:
    cwd = Path.cwd()
    os.chdir(app_dir)  # an app may read files next to it
    try:
        return runpy.run_path(str(app_dir / "app.py"))
    finally:
        os.chdir(cwd)


def title_and_summary(source: str) -> tuple[str, str]:
    """Title from the docstring's first line before ':', summary from the rest."""
    doc = ast.get_docstring(ast.parse(source)) or ""
    first, _, rest = doc.partition("\n")
    title, _, lead = first.partition(":")
    body = [line for line in rest.strip().splitlines() if not line.startswith("Run:")]
    summary = re.sub(r"\s+", " ", " ".join([lead, *body])).strip()
    return title.strip(), summary[:1].upper() + summary[1:]


def section(name: str, app_dir: Path) -> str:
    source = (app_dir / "app.py").read_text(encoding="utf-8")
    title, summary = title_and_summary(source)
    files = sorted(
        p
        for p in app_dir.iterdir()
        if p.is_file() and p.name != "app.py" and not p.name.startswith(".")
    )
    url = shinylive.url_encode(app_dir / "app.py", files=files, mode="editor")
    return "\n".join(
        [
            f"## {title}",
            "",
            summary,
            "",
            # No caption: the heading names the picture
            f'![](images/generated/gallery-{name}.svg){{width=60% fig-alt="{title}"}}',
            "",
            f"[Try it in your browser]({url}) · "
            f"[Source](https://github.com/kenjisato/shinymap/tree/{BRANCH}/"
            f"packages/shinymap/python/examples/gallery/{name})",
            "",
            "```python",
            source.rstrip(),
            "```",
            "",
        ]
    )


def main() -> None:
    apps = sorted(p.parent.name for p in GALLERY.glob("*/app.py"))
    missing = [name for name in apps if name not in PICTURES]
    if missing:
        raise SystemExit(f"_gallery.py: add a picture to PICTURES for {missing}")
    IMAGES.mkdir(parents=True, exist_ok=True)
    sections = [INTRO]
    for name, picture in PICTURES.items():
        app_dir = GALLERY / name
        picture(load(app_dir)).to_svg(IMAGES / f"gallery-{name}.svg", fit=True)
        sections.append(section(name, app_dir))
    PAGE.write_text("\n".join(sections), encoding="utf-8")


if __name__ == "__main__":
    main()
