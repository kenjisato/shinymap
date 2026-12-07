"""Leak test: a bare @render_map uses the startup run's output settings (spec 008 US2)."""

from _express_probe import next_color
from shiny.express import input, output_args, ui

from shinymap import Map, aes, render_map
from shinymap.outline import load_sample

JAPAN = load_sample("japan")
COLOR = next_color()  # differs on every run of this file
ui.input_action_button("go", "Re-render")


@output_args(aes=aes.Shape(fill_color=COLOR))
@render_map
def result():
    input.go()
    return Map(JAPAN)
