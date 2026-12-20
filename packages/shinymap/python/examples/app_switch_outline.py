"""Switch the map: return Map(outline) from @render_map.

output_map() stays in the UI; the outline comes from Map() and changes with the
choice. The tooltips and the data follow the chosen map: keep only the regions it has.
To switch the mode instead, build the map in @render.ui (see the Maps page).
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
    output_map("result", mode=Display(clickable=True)),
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
