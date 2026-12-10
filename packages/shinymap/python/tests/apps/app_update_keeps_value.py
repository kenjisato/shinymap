"""update_map without value= keeps an input_map's current selection; value= sets it (#155)."""

from shiny import App, reactive, render, ui

from shinymap import Outline, input_map, update_map

OUTLINE = Outline.from_dict(
    {
        "a": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
        "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
        "_metadata": {"viewBox": "0 0 100 50"},
    }
)

app_ui = ui.page_fluid(
    input_map("m", OUTLINE, mode="multiple", value={"a": 1}),
    ui.input_action_button("tips", "Update tooltips"),
    ui.input_action_button("clear", "Clear"),
    ui.output_text("values"),
)


def server(input, output, session):
    @reactive.effect
    @reactive.event(input.tips)
    def _():
        update_map("m", tooltips={"a": "A", "b": "B"})

    @reactive.effect
    @reactive.event(input.clear)
    def _clear():
        update_map("m", value={})

    @render.text
    def values():
        return f"m={input.m()}"


app = App(app_ui, server)
