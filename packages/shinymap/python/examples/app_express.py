"""Shiny Express: an input map, a clickable output map, and its SVG download.

Run: shiny run app_express.py
"""

from shiny import req
from shiny.express import input, render, ui

from shinymap import Map, StillLife, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")

ui.h3("Pick prefectures")
input_map("pick", JAPAN, mode="multiple")

ui.h3("Your picks, in orange; click one")
with output_map("result", JAPAN, mode=Display(clickable=True)):

    @render_map
    def result():
        return Map(fill_color={p: "orange" for p in input.pick()})


@render.text
def clicked():
    region = req(input.result_click())  # nothing until the first click
    return f"You clicked {JAPAN.metadata['names']['en'][region]}."


@render.download_button(filename="picks.svg", label="Save the map as SVG")
def save():
    yield StillLife(result).to_svg()
