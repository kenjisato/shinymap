"""output_map built in @render.ui with this session's color; for the #71 session tests."""

from shiny import App, render, ui

from shinymap import Map, Outline, StillLife, aes, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})

app_ui = ui.page_fluid(
    ui.input_text("color", None, "gray"),
    ui.input_action_button("again", "again"),
    ui.output_ui("slot"),
    ui.output_text("still"),
)


def server(input, output, session):
    @render.ui
    def slot():
        return output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color=input.color())))

    @render_map
    def result():
        input.again()
        return Map()

    @render.text
    def still():
        input.again()
        return StillLife(Map(), map_id="result").aes("a")["fill_color"]


app = App(app_ui, server)
