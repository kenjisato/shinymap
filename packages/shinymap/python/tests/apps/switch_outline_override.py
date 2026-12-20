"""app_switch_outline.py with an outline in output_map(): Map()'s outline wins."""

from shiny import App, render, ui

from shinymap import Map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

OUTLINES = {"japan": load_sample("japan"), "us_states": load_sample("us_states")}

# One table for both maps: Tokyo, Osaka, California, New York.
HIGHLIGHT = {"13": "tomato", "27": "gold", "CA": "steelblue", "NY": "plum"}

app_ui = ui.page_fluid(
    ui.input_radio_buttons(
        "which", "Map", {"japan": "Japan", "us_states": "US states"}, inline=True
    ),
    output_map("result", OUTLINES["japan"], mode=Display(clickable=True)),
    ui.output_text("clicked"),
)


def server(input, output, session):
    @render_map
    def result():
        outline = OUTLINES[input.which()]
        fill = {k: v for k, v in HIGHLIGHT.items() if k in outline.regions}
        return Map(outline, tooltips=outline.metadata["names"]["en"], fill_color=fill)

    @render.text
    def clicked():
        names = OUTLINES[input.which()].metadata["names"]["en"]
        # The last click may be a region of the other map
        if not input.result_click.is_set() or input.result_click() not in names:
            return "Click a region"
        return f"Clicked: {names[input.result_click()]}"


app = App(app_ui, server)
