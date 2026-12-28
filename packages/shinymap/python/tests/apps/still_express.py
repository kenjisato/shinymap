"""Express: StillLife(result) draws the map its output shows (spec 008 US4).

Each run of the file takes its own color for region "b" (see _run_counter), so two
sessions draw different maps. Module "m1"'s `result` is also read from outside it.
"""

from _run_counter import runs
from shiny import render
from shiny.express import input, module, ui

from shinymap import Map, Outline, StillLife, aes, output_map, render_map

COLORS = ["gray", "plum", "tomato", "gold", "teal"]
color = COLORS[next(runs) % len(COLORS)]

OUTLINE = Outline.from_dict(
    {"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z", "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z"}
)

ui.input_text("color", None, "orange")

with output_map("result", OUTLINE, aes=aes.ByGroup(b=aes.Shape(fill_color=color))):

    @render_map
    def result():
        return Map(fill_color={"a": input.color()})


@render.text
def still():
    picture = StillLife(result)
    return f"{picture.aes('a')['fill_color']} {picture.aes('b')['fill_color']}"


@module
def pair(input, output, session, b_color):
    with output_map("result", OUTLINE, aes=aes.ByGroup(b=aes.Shape(fill_color=b_color))):

        @render_map
        def result():
            return Map()

    @render.text
    def still():
        return StillLife(result).aes("b")["fill_color"]

    return result


m1_result = pair("m1", "navy")
pair("m2", "gold")


@render.text
def outside():
    return StillLife(m1_result).aes("b")["fill_color"]
