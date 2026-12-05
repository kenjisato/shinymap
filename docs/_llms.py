"""Order llms.txt and write llms-full.txt (Quarto post-render script).

Quarto's `llms-txt: true` writes one `.llms.md` per page and an `llms.txt` that lists
them in render order, with no sections. This rewrites `llms.txt` with the guide first
(in the order `vignettes/index.qmd` links the pages) and the Python API in the order of
the quartodoc sections, and writes `llms-full.txt`: all of those pages in one file.
"""

import os
import re
from pathlib import Path

import yaml

DOCS = Path(__file__).parent
SITE = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", DOCS / "_site"))


def title_of(md: Path) -> str:
    first = md.read_text(encoding="utf-8").lstrip().splitlines()[0]
    return first.lstrip("# ").strip() if first.startswith("#") else md.stem


def main() -> None:
    config = yaml.safe_load((DOCS / "_quarto.yml").read_text(encoding="utf-8"))
    linked = re.findall(r"\(([\w-]+)\.qmd\)", (DOCS / "vignettes/index.qmd").read_text())
    guide = ["index", "vignettes/index", *[f"vignettes/{name}" for name in linked], "gallery"]

    reference: list[tuple[str, list[str]]] = [("Python API", ["python/index"])]
    for section in config["quartodoc"]["sections"]:
        # An entry is a name, or a mapping with options such as `dynamic:`.
        names = [e if isinstance(e, str) else e["name"] for e in section["contents"]]
        pages = [f"python/{name}" for name in names]
        reference.append((f"Python API: {section['title']}", pages))

    lines = [f"# {config['website']['title']}", "", f"> {config['website']['description']}", ""]
    full: list[str] = []
    for heading, pages in [("Guide", guide), *reference]:
        found = [p for p in pages if (SITE / f"{p}.llms.md").exists()]
        if not found:
            continue
        lines += [f"## {heading}", ""]
        for page in found:
            md = SITE / f"{page}.llms.md"
            lines.append(f"- [{title_of(md)}]({page}.llms.md)")
            full += [f"<!-- {page}.llms.md -->", md.read_text(encoding="utf-8").strip(), ""]
        lines.append("")

    (SITE / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    (SITE / "llms-full.txt").write_text("\n".join(full), encoding="utf-8")


if __name__ == "__main__":
    main()
