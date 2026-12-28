"""A page-scope output_map (built at import) placed later by @render.ui."""

from shiny import App, render, ui

from shinymap import Map, Outline, aes, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})
PREBUILT = output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color="plum")))

app_ui = ui.page_fluid(ui.input_action_button("show", "show"), ui.output_ui("slot"))


def server(input, output, session):
    @render.ui
    def slot():
        return PREBUILT if input.show() else None

    @render_map
    def result():
        return Map()


app = App(app_ui, server)
