"""An output map recolored on each click, for the in-place redraw tests (#245)."""

from shiny import App, reactive, ui

from shinymap import Map, Outline, output_map, render_map
from shinymap.mode import Display

outline = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z", "b": "M 0 0 L 0 10 L 10 10 Z"})

app_ui = ui.page_fluid(
    ui.input_checkbox("fail", "Fail"),
    output_map("board", outline, mode=Display(clickable=True)),
)


def server(input, output, session):
    painted = reactive.value({})

    @reactive.effect
    @reactive.event(input.board_click)
    def _():
        painted.set({**painted(), input.board_click(): "tomato"})

    @render_map
    def board():
        if input.fail():
            raise ValueError("drawing failed")
        return Map(fill_color=painted())


app = App(app_ui, server)
