"""update_map(outline=) switches an input_map's regions; fill_color= then names them (#155)."""

from shiny import App, reactive, render, ui

from shinymap import Legend, Outline, aes, input_map, update_map

OUTLINES = {
    "ab": Outline.from_dict(
        {
            "a": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
            "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
            "_metadata": {"viewBox": "0 0 100 50"},
        }
    ),
    "cde": Outline.from_dict(
        {
            "c": "M 0 0 L 25 0 L 25 25 L 0 25 Z",
            "d": "M 30 0 L 55 0 L 55 25 L 30 25 Z",
            "e": "M 60 0 L 85 0 L 85 25 L 60 25 Z",
            "_metadata": {"viewBox": "0 0 100 30"},
        }
    ).move_layer("overlay", "e"),
}

app_ui = ui.page_fluid(
    ui.input_radio_buttons("which", "Map", list(OUTLINES), inline=True),
    ui.input_action_button("paint", "Paint c"),
    input_map(
        "m",
        OUTLINES["ab"],
        mode="multiple",
        tooltips={"a": "A", "b": "B"},
        aes=aes.ByState(base=aes.Shape(fill_color="white")),
        legend=Legend(),
    ),
    ui.output_text("values"),
)


def server(input, output, session):
    @reactive.effect
    @reactive.event(input.which, ignore_init=True)
    def _switch():
        outline = OUTLINES[input.which()]
        tips = {rid: rid.upper() for rid in outline.regions}
        update_map("m", outline=outline, tooltips=tips)

    @reactive.effect
    @reactive.event(input.paint)
    def _paint():
        update_map("m", fill_color={"c": "tomato"})

    @render.text
    def values():
        return f"m={input.m()}"


app = App(app_ui, server)
