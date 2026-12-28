"""A Legend on output_map() built in @render.ui, titled per session; for the #71 tests."""

from shiny import App, render, ui

from shinymap import Legend, Map, Outline, StillLife, aes, output_map, render_map
from shinymap.mode import Display

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})
MODE = Display(aes=aes.Indexed(fill_color=["white", "gold"]))

app_ui = ui.page_fluid(
    ui.input_text("title", None, "none"),
    ui.input_action_button("again", "again"),
    ui.output_ui("slot"),
    ui.output_text("still"),
)


def server(input, output, session):
    @render.ui
    def slot():
        return output_map("result", OUTLINE, mode=MODE, legend=Legend(title=input.title()))

    @render_map
    def result():
        input.again()
        return Map()

    @render.text
    def still():
        input.again()
        return StillLife(Map(), map_id="result").to_svg()


app = App(app_ui, server)
