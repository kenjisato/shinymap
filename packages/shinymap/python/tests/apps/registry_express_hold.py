"""Express, output_map + @render_map in ui.hold(): each run of the file gets its own color.

The startup run builds the page; each session's run records that session's settings.
"""

from _run_counter import runs
from shiny import render
from shiny.express import input, ui

from shinymap import Map, Outline, aes, output_map, render_map

COLORS = ["gray", "plum", "tomato", "gold", "teal"]
color = COLORS[next(runs) % len(COLORS)]

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})

ui.input_action_button("again", "again")
output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color=color)))

with ui.hold():

    @render_map
    def result():
        input.again()
        return Map()


@render.text
def run_color():
    return color
