"""A Core module whose UI holds a static output_map: a namespaced page key."""

from shiny import App, module, ui

from shinymap import Map, Outline, aes, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})


@module.ui
def map_ui(color):
    return output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color=color)))


@module.server
def map_server(input, output, session):
    @render_map
    def result():
        return Map()


app_ui = ui.page_fluid(map_ui("m1", "plum"), map_ui("m2", "tomato"))


def server(input, output, session):
    map_server("m1")
    map_server("m2")


app = App(app_ui, server)
