"""Static Core UI: output_map at import, so its settings are in page scope under one key."""

from shiny import App, ui

from shinymap import Map, Outline, aes, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})

app_ui = ui.page_fluid(
    output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color="plum")))
)


def server(input, output, session):
    @render_map
    def result():
        return Map()


app = App(app_ui, server)
