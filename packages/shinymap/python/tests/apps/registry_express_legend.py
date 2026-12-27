"""Express: a Legend on output_map(), titled per run of the file; for the #71 tests."""

from _run_counter import runs
from shiny import render
from shiny.express import input, ui

from shinymap import Legend, Map, Outline, aes, output_map, render_map
from shinymap.mode import Display

title = f"run{next(runs)}"

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})
MODE = Display(aes=aes.Indexed(fill_color=["white", "gold"]))

ui.input_action_button("again", "again")
output_map("result", OUTLINE, mode=MODE, legend=Legend(title=title))

with ui.hold():

    @render_map
    def result():
        input.again()
        return Map()


@render.text
def run_title():
    return title
