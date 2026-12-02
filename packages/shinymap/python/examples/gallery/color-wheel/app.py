"""Color wheel: click a slice to pick one color.

Twelve slices drawn as SVG paths, each filled with its own color. With
mode="single" the wheel works like radio buttons: input.color() is the chosen
slice's ID, or None before the first click.

Run: shiny run app.py
"""

import math

from shiny import App, render, ui

from shinymap import Outline, aes, input_map

COLORS = {
    "red": "#ef4444",
    "orange": "#f97316",
    "amber": "#f59e0b",
    "yellow": "#eab308",
    "lime": "#84cc16",
    "green": "#22c55e",
    "teal": "#14b8a6",
    "cyan": "#06b6d4",
    "blue": "#3b82f6",
    "indigo": "#6366f1",
    "purple": "#a855f7",
    "pink": "#ec4899",
}


def wedge(i: int, n: int = 12, r: float = 100, inner: float = 40) -> str:
    """Path of slice i of n: a ring segment around (0, 0), starting at the top."""
    a0, a1 = (2 * math.pi * k / n - math.pi / 2 for k in (i, i + 1))
    corners = ((r, a0), (r, a1), (inner, a1), (inner, a0))
    p = [(rad * math.cos(a), rad * math.sin(a)) for rad, a in corners]
    return (
        f"M{p[0][0]:.2f} {p[0][1]:.2f} A{r} {r} 0 0 1 {p[1][0]:.2f} {p[1][1]:.2f} "
        f"L{p[2][0]:.2f} {p[2][1]:.2f} A{inner} {inner} 0 0 0 {p[3][0]:.2f} {p[3][1]:.2f} Z"
    )


# The viewBox leaves room for the thick outline of a chosen slice at the rim
wheel = Outline.from_dict(
    {
        **{name: wedge(i) for i, name in enumerate(COLORS)},
        "_metadata": {"viewBox": "-105 -105 210 210"},
    }
)

# Each slice keeps its own color; the chosen one gets a thick dark outline
wheel_aes = aes.ByGroup(
    **{
        name: aes.ByState(
            base=aes.Shape(fill_color=hex_, stroke_color="#ffffff", stroke_width=2),
            hover=aes.Shape(stroke_color="#1f2937", stroke_width=2),
            select=aes.Shape(fill_color=hex_, stroke_color="#1f2937", stroke_width=4),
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
        swatch = ui.span(
            style=f"display:inline-block;width:1em;height:1em;background:{COLORS[name]}"
        )
        return ui.p("Chosen: ", swatch, f" {name} ({COLORS[name]})")


app = App(app_ui, server)
