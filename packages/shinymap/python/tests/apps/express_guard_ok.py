"""Guard: a render function inside the with block reaches the block."""

import _express_probe
from shiny.express import ui  # noqa: F401  (makes this an Express app)

from shinymap import Map, Outline, output_map, render_map
from shinymap.mode import Display

OUTLINE = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})

with output_map("result", OUTLINE, mode=Display(clickable=True)):

    @render_map
    def result():
        return Map()

    _express_probe.seen.append(result)
