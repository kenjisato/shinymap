"""app_ui as a function of the request: ?color= sets this page's output_map color."""

from shiny import App, ui

from shinymap import Map, Outline, aes, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})


def app_ui(request):
    color = request.query_params.get("color", "gray")
    return ui.page_fluid(
        ui.input_action_button("again", "again"),
        output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color=color))),
    )


def server(input, output, session):
    @render_map
    def result():
        input.again()
        return Map()


app = App(app_ui, server)
