"""Express: with output_map(...) around @render_map (spec 008 US1)."""

from shiny.express import input, render

from shinymap import Map, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")

input_map("pick", JAPAN, mode="multiple")

with output_map("result", JAPAN, mode=Display(clickable=True)):

    @render_map
    def result():
        return Map(fill_color={p: "orange" for p in input.pick()})


@render.text
def clicked():
    return f"clicked: {input.result_click()}"
