"""Switch the map itself: output_map() built in @render.ui.

The outline and the mode belong to output_map(), on the UI side. To change them while
the app runs, rebuild output_map() in @render.ui and place it with ui.output_ui(), which
is for UI the server builds. To change only colors or values, keep output_map() as it is
and return a different Map() from @render_map.

The data passed to Map() follows the chosen map: keep only the regions the map has.
"""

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
    ui.output_ui("map_slot"),
    ui.output_text("clicked"),
)


def server(input, output, session):
    @render.ui
    def map_slot():
        outline = OUTLINES[input.which()]
        return output_map(
            "result",
            outline,
            mode=Display(clickable=True),
            tooltips=outline.metadata["names"]["en"],
        )

    @render_map
    def result():
        outline = OUTLINES[input.which()]
        fill = {k: v for k, v in HIGHLIGHT.items() if k in outline.regions}
        return Map(fill_color=fill)

    @render.text
    def clicked():
        if not input.result_click.is_set():
            return "Click a region"
        region = input.result_click()
        names = OUTLINES[input.which()].metadata["names"]["en"]
        return f"Clicked: {names.get(region, region)}"


app = App(app_ui, server)
