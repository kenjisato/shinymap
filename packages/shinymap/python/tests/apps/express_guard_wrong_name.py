"""Guard: the render function inside must have the block's ID."""

from shiny.express import ui  # noqa: F401  (makes this an Express app)

from shinymap import Map, Outline, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})

with output_map("result", OUTLINE):

    @render_map
    def other():
        return Map()
