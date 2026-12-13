"""Leak test: output_map + ui.hold() still shares settings between sessions (#71)."""

from _express_probe import next_color
from shiny.express import input, ui

from shinymap import Map, aes, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")
COLOR = next_color()  # differs on every run of this file
MODE = Display(aes=aes.Indexed(fill_color=["whitesmoke", COLOR]))
ui.input_action_button("go", "Re-render")

output_map("result", JAPAN, mode=MODE)

with ui.hold():

    @render_map
    def result():
        input.go()
        return Map(value={"13": 1})
