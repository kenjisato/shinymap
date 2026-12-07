"""Guard: only the render function may be inside the block."""

from shiny.express import ui

from shinymap import Map, Outline, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})

with output_map("result", OUTLINE):
    ui.p("not allowed here")

    @render_map
    def result():
        return Map()
