"""Express: the with form inside @express.module, two instances (spec 008 FR-006)."""

from shiny.express import module, render

from shinymap import Map, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")


@module
def map_pair(input, output, session, color):
    input_map("pick", JAPAN, mode="multiple")

    with output_map("result", JAPAN, mode=Display(clickable=True)):

        @render_map
        def result():
            return Map(fill_color={p: color for p in input.pick()})

    @render.text
    def clicked():
        return f"clicked: {input.result_click()}"


map_pair("a", "orange")
map_pair("b", "teal")
