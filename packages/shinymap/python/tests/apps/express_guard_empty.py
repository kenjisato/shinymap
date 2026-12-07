"""Guard: a with block without its render function is an error."""

from shiny.express import ui  # noqa: F401  (makes this an Express app)

from shinymap import Map, Outline, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})

with output_map("result", OUTLINE):
    pass


@render_map
def result():
    return Map()
