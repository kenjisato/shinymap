"""Core: StillLife(result) draws the map its output shows (spec 008 US4).

Two module instances; module "m1"'s `result` is also read from outside it.
"""

from shiny import App, module, render, ui

from shinymap import Map, Outline, StillLife, aes, output_map, render_map

OUTLINE = Outline.from_dict(
    {"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z", "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z"}
)


@module.ui
def pair_ui(b_color):
    return ui.TagList(
        output_map("result", OUTLINE, aes=aes.ByGroup(b=aes.Shape(fill_color=b_color))),
        ui.output_text("still"),
    )


@module.server
def pair_server(input, output, session):
    @render_map
    def result():
        return Map()

    @render.text
    def still():
        return StillLife(result).aes("b")["fill_color"]

    return result


app_ui = ui.page_fluid(
    ui.input_text("color", None, "orange"),
    output_map("result", OUTLINE, aes=aes.ByGroup(b=aes.Shape(fill_color="gray"))),
    ui.output_text("still"),
    pair_ui("m1", "navy"),
    pair_ui("m2", "gold"),
    ui.output_text("outside"),
)


def server(input, output, session):
    @render_map
    def result():
        return Map(fill_color={"a": input.color()})

    @render.text
    def still():
        picture = StillLife(result)
        return f"{picture.aes('a')['fill_color']} {picture.aes('b')['fill_color']}"

    m1_result = pair_server("m1")
    pair_server("m2")

    @render.text
    def outside():
        return StillLife(m1_result).aes("b")["fill_color"]


app = App(app_ui, server)
