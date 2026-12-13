"""Express: StillLife(Map(...), map=out) draws what the with block shows (spec 008 US4)."""

from shiny.express import input, render

from shinymap import Map, StillLife, aes, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

JAPAN = load_sample("japan")
MODE = Display(aes=aes.Indexed(fill_color=["whitesmoke", "orange"]))

input_map("pick", JAPAN, mode="multiple")


def picture():
    return Map(value={p: 1 for p in input.pick()})


with output_map("result", JAPAN, mode=MODE) as out:

    @render_map
    def result():
        return picture()


@render.text
def svg_colors():
    svg = StillLife(picture(), map=out).to_svg() or ""
    return "orange in picture" if 'fill="orange"' in svg else "no orange"
