"""Selecting regions on a map colored by data: input_map and output_map side by side.

Both maps color each region by a value and keep that color when it is selected;
the selection shows as a dark outline. The left one is an input_map: the selection
is input.colored_in(). The right one is an output_map: clicks arrive as
input.colored_out_click() and the server keeps the selection.

Run: shiny run app_colored_selection.py
"""

from shiny import App, reactive, render, ui

from shinymap import Map, aes, input_map, output_map, render_map
from shinymap.aes.color import scale_continuous
from shinymap.mode import Display

from shared import DEMO_OUTLINE

region_ids = list(DEMO_OUTLINE.main_regions())
values = {"circle": 10.0, "square": 55.0, "triangle": 90.0}
colors = scale_continuous(values, region_ids, vmin=0, vmax=100)

# Per region: the data color in every state; selection adds a dark outline
keep_color = aes.ByGroup(
    **{
        rid: aes.ByState(
            base=aes.Shape(fill_color=c),
            select=aes.Shape(fill_color=c, stroke_color="#0f172a", stroke_width=3),
        )
        for rid, c in colors.items()
    }
)

app_ui = ui.page_fluid(
    ui.layout_columns(
        ui.card(
            ui.card_header("input_map"),
            input_map("colored_in", DEMO_OUTLINE, mode="multiple", aes=keep_color),
            ui.output_text("chosen_in"),
        ),
        ui.card(
            ui.card_header("output_map"),
            output_map(
                "colored_out", DEMO_OUTLINE, mode=Display(clickable=True), aes=keep_color
            ),
            ui.output_text("chosen_out"),
        ),
    ),
)


def server(input, output, session):
    @render.text
    def chosen_in():
        return "Selected: " + ", ".join(sorted(input.colored_in()))

    picked = reactive.value(frozenset())

    @reactive.effect
    @reactive.event(input.colored_out_click)
    def _():
        picked.set(picked() ^ {input.colored_out_click()})  # click toggles

    @render_map
    def colored_out():
        return Map(value={rid: 1 for rid in picked()})

    @render.text
    def chosen_out():
        return "Selected: " + ", ".join(sorted(picked()))


app = App(app_ui, server)
