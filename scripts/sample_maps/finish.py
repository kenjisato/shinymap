"""Maintainer-only: turn mapshaper's SVGs into the bundled sample outlines.

Run through ``build.sh`` (``make sample-maps``): ``python finish.py <work-dir>`` reads
``<name>.svg`` and ``<name>_names.csv`` there and writes
``src/shinymap/outline/sample/<name>.json``. Each map has its own module (``world.py``,
``us_states.py``, ``japan.py``) with ``build()`` and ``validate()``; ``common.py`` holds the
steps they share. ``validate()`` is also used by the tests on the committed JSON, so it needs
no network.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves it out

import common  # noqa: E402
import japan  # noqa: E402
import us_states  # noqa: E402
import world  # noqa: E402

from shinymap.outline import Outline  # noqa: E402

MAPS = {m.SPEC["name"]: m for m in (world, us_states, japan)}


def validate(name: str, outline: Outline) -> None:
    """Fail loudly if ``outline`` does not match data-model.md for sample map ``name``."""
    MAPS[name].validate(outline)


def main(work: Path) -> None:
    for name, module in MAPS.items():
        outline = module.build(work)
        out = common.SAMPLE_DIR / f"{name}.json"
        outline.to_json(out)
        validate(name, Outline.from_json(out))  # what is on disk is what gets validated
        print(f"{name}: {len(outline.main_regions())} regions, {out.stat().st_size} bytes")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
