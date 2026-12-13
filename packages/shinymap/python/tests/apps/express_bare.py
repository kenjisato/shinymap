"""Express: @render_map alone draws a map (spec 008 US3)."""

from shiny.express import ui

from shinymap import Map, render_map
from shinymap.outline import load_sample

JAPAN = load_sample("japan")

ui.h3("A map")


@render_map
def result():
    return Map(JAPAN, fill_color={"13": "orange"})
