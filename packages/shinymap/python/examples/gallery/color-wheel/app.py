"""Color wheel: click a circle to pick one color.

Twelve circles in a ring, one for each 30 degrees of hue at full saturation.
Choosing a circle never changes its color: the chosen one only grows by an
outline in its own color. With mode="single" the wheel works like radio
buttons: input.color() is the chosen circle's ID, or None before the first
click.

Run: shiny run app.py
"""

import math

from shiny import App, render, ui

from shinymap import Outline, aes, input_map
from shinymap.svg import Circle

# hsl(30 * i, 100%, 50%) for i = 0 ... 11
COLORS = {
    "red": "#ff0000",
    "orange": "#ff8000",
    "yellow": "#ffff00",
    "chartreuse": "#80ff00",
    "green": "#00ff00",
    "spring-green": "#00ff80",
    "cyan": "#00ffff",
    "azure": "#0080ff",
    "blue": "#0000ff",
    "violet": "#8000ff",
    "magenta": "#ff00ff",
    "rose": "#ff0080",
}


def dot(i: int, n: int = 12, ring: float = 80, r: float = 14) -> Circle:
    """Circle i of n on a ring around (0, 0), starting at the top."""
    a = 2 * math.pi * i / n - math.pi / 2
    return Circle(cx=round(ring * math.cos(a), 2), cy=round(ring * math.sin(a), 2), r=r)


# The viewBox leaves room for the outline that makes a chosen circle grow
wheel = Outline(
    regions={name: [dot(i)] for i, name in enumerate(COLORS)},
    metadata={"viewBox": "-105 -105 210 210"},
)

# No outline and no hover effect, so nothing but the hue reaches the eye; the
# chosen circle gets a thick outline in its own color
wheel_aes = aes.ByGroup(
    **{
        name: aes.ByState(
            base=aes.Shape(fill_color=hex_, stroke_width=0),
            hover=None,
            select=aes.Shape(fill_color=hex_, stroke_color=hex_, stroke_width=10),
        )
        for name, hex_ in COLORS.items()
    }
)

app_ui = ui.page_fixed(
    ui.h3("Pick a color"),
    input_map("color", wheel, mode="single", aes=wheel_aes, height="320px"),
    ui.output_ui("chosen"),
)


def server(input, output, session):
    @render.ui
    def chosen():
        name = input.color()
        if name is None:
            return ui.p("Chosen: none")
        swatch = ui.div(
            style=f"width:6em;height:6em;background:{COLORS[name]};margin-bottom:0.5em"
        )
        return ui.div(swatch, ui.p(f"Chosen: {name} ({COLORS[name]})"))


app = App(app_ui, server)
