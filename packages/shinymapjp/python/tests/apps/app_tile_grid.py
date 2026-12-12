"""Test app: input_map on both tile grids, values shown as text."""

from shiny import App, render, ui
from shinymap import input_map

from shinymapjp import tile_grid

app_ui = ui.page_fluid(
    input_map("square", tile_grid("square"), mode="multiple"),
    ui.output_text("square_value"),
    input_map("hex", tile_grid("hex"), mode="multiple"),
    ui.output_text("hex_value"),
)


def server(input, output, session):
    @render.text
    def square_value():
        return repr(input.square())

    @render.text
    def hex_value():
        return repr(input.hex())


app = App(app_ui, server)
