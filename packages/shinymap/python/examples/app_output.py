"""Showcase of output_map with dynamic data from server."""

from shared import DEMO_OUTLINE, TOOLTIPS
from shiny import App, ui

from shinymap import Map, aes, output_map, render_map
from shinymap.aes.color import scale_sequential, SEQUENTIAL_BLUE
from shinymap.mode import Display


rids = list(DEMO_OUTLINE.regions.keys())

# Single Select -------------------

_ui_single = ui.card(
    ui.card_header("Single Select"),
    ui.input_select(
        "single_select_input",
        "Select a Region",
        rids
    ),
    output_map("single_select_output", DEMO_OUTLINE, tooltips=TOOLTIPS),
)

_ui_multiple = ui.card(
    ui.card_header("Multiple Select"),
    ui.input_selectize(
        "multiple_select_input",
        "Select Regions",
        rids,
        multiple=True,
    ),
    output_map("multiple_select_output", DEMO_OUTLINE, tooltips=TOOLTIPS),
)

def ui_input_numeric(rid):
    return ui.input_numeric(rid, rid.capitalize(), 0, min=0, max=10)

_ui_count = ui.card(
    ui.card_header("Value-based Coloring"),
    ui.layout_column_wrap(
        *[ui_input_numeric(rid) for rid in rids],
        width=1/3,
    ),
    output_map("alpha_output", DEMO_OUTLINE, tooltips=TOOLTIPS),
)

# The same counts shown as opacity: Display(aes=aes.Indexed(...)) maps each value
# (clamped to the last entry) to a look; no selection overlay is drawn over it
_ui_opacity = ui.card(
    ui.card_header("Value as Opacity"),
    output_map(
        "opacity_output",
        DEMO_OUTLINE,
        tooltips=TOOLTIPS,
        mode=Display(aes=aes.Indexed(fill_color="#ef4444", fill_opacity=[0, 0.25, 0.5, 0.75, 1])),
    ),
)



# Put them together ---------------
ui_output = ui.page_fixed(
    ui.h2("Output Maps"),
    ui.p("This demo showcases output maps with dynamic data."),
    ui.layout_column_wrap(
        _ui_single,
        _ui_multiple,
        _ui_count,
        _ui_opacity,
        width=1/2,
    )
)

def server_output(input, output, session):
    @render_map
    def single_select_output():
        selected = input.single_select_input()
        # value > 0 means selected (highlighted)
        return Map(value={selected: 1} if selected else {})

    @render_map
    def multiple_select_output():
        selected = input.multiple_select_input() or []
        # value > 0 means selected (highlighted)
        return Map(value={s: 1 for s in selected})

    @render_map
    def alpha_output():
        counts = {rid: input[rid]() or 0 for rid in rids}
        # Use scale_sequential to generate fill colors based on counts
        fills = scale_sequential(counts, rids, palette=SEQUENTIAL_BLUE, max_count=10)
        return Map(fill_color=fills)

    @render_map
    def opacity_output():
        return Map(value={rid: input[rid]() or 0 for rid in rids})


app = App(ui_output, server_output)
