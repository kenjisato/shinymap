"""Core: StillLife(Map(...), map=out) with `out = output_map(...)` in a static UI (spec 008 US4)."""

from shiny import App, render, ui

from shinymap import Map, StillLife, aes, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")
MODE = Display(aes=aes.Indexed(fill_color=["whitesmoke", "orange"]))

out = output_map("result", JAPAN, mode=MODE)

app_ui = ui.page_fluid(
    input_map("pick", JAPAN, mode="multiple"),
    out,
    ui.output_text("svg_colors"),
)


def server(input, output, session):
    def picture():
        return Map(value={p: 1 for p in input.pick()})

    @render_map
    def result():
        return picture()

    @render.text
    def svg_colors():
        svg = StillLife(picture(), map=out).to_svg() or ""
        return "orange in picture" if 'fill="orange"' in svg else "no orange"


app = App(app_ui, server)
