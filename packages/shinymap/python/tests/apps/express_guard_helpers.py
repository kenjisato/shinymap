"""Guard: code that displays nothing may sit in the block next to its render function."""

import _express_probe
from shiny import reactive
from shiny.express import ui  # noqa: F401  (makes this an Express app)

from shinymap import Map, Outline, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})

with output_map("result", OUTLINE):
    color = "orange"

    @reactive.calc
    def fill():
        return {"a": color}

    @render_map
    def result():
        return Map(fill_color=fill())

    _express_probe.seen.append(result)
