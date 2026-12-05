"""The bundled palettes on a map: pick one and the map is recolored at once.

Every color of the chosen palette is on the map: sequential palettes run from
count 0 in the north to the highest count in the south, the others repeat their
states or categories from prefecture to prefecture. The palettes aim to read
well for everyone (Color Universal Design, CUD). "CUD check" helps you check
that: it recolors the map with simulated protanopia, deuteranopia or
tritanopia. The app names the model and library behind the simulation
(CUD_NOTE below).

Needs colour-science, which the `demo` extra installs (pip install "shinymap[demo]").

Run:
    uv run shiny run packages/shinymap/python/examples/app_palettes.py
"""

import colour
import numpy as np
from shiny import App, reactive, render, ui

from shinymap import Map, output_map, render_map
from shinymap.aes import color
from shinymap.outline import load_sample

OUTLINE = load_sample("japan")
CODES = sorted(OUTLINE.metadata["names"]["en"])  # "01" (Hokkaido) to "47" (Okinawa)

# name -> (family, label of each color)
PALETTES = {
    "SEQUENTIAL_BLUE": ("sequential", [f"count {i}" for i in range(7)]),
    "SEQUENTIAL_GREEN": ("sequential", [f"count {i}" for i in range(7)]),
    "SEQUENTIAL_ORANGE": ("sequential", [f"count {i}" for i in range(7)]),
    "BINARY_TOGGLE": ("binary", ["off", "on"]),
    "BINARY_GREEN": ("binary", ["off", "on"]),
    "BINARY_RED": ("binary", ["off", "on"]),
    "HUE_CYCLE_4": ("cycle", ["unrated", "bad", "okay", "good"]),
    "SENTIMENT_3": ("cycle", ["negative", "neutral", "positive"]),
    "PRIORITY_5": ("cycle", ["none", "low", "medium", "high", "critical"]),
    "LIKERT_5": (
        "cycle",
        ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"],
    ),
    "QUALITATIVE": ("qualitative", [f"category {c}" for c in "ABCDEFG"]),
}

# How each family is used in an app
USAGE = {
    "sequential": "colors = scale_sequential(counts, region_ids, palette={name})",
    "binary": "mode = Multiple(aes=aes.Indexed(fill_color={name}))",
    "cycle": "mode = Cycle(n={n}, aes=aes.Indexed(fill_color={name}))",
    "qualitative": "colors = scale_qualitative(categories, region_ids, palette={name})",
}

CHOICES: dict[str, dict[str, str]] = {}
for _name, (_family, _) in PALETTES.items():
    CHOICES.setdefault(_family.capitalize(), {})[_name] = _name

# "CUD check" view -> deficiency name in colour-science (severity 1.0 = dichromacy)
DEFICIENCY = {"protan": "Protanomaly", "deutan": "Deuteranomaly", "tritan": "Tritanomaly"}


def simulate(hex_color: str, view: str) -> str:
    """The color under the simulated view ("original" returns it unchanged)."""
    if view == "original":
        return hex_color
    matrix = colour.blindness.matrix_cvd_Machado2009(DEFICIENCY[view], 1.0)
    linear = colour.cctf_decoding(colour.notation.HEX_to_RGB(hex_color), function="sRGB")
    srgb = colour.cctf_encoding(np.clip(matrix @ linear, 0, 1), function="sRGB")
    return "#" + "".join(f"{round(float(c) * 255):02x}" for c in srgb)


CUD_NOTE = f"""
**CUD check.** The palettes aim to read well for everyone (Color Universal
Design). This view helps check that with a simulation. It follows Machado, Oliveira & Fernandes (2009),
"A Physiologically-based Model for Simulation of Color Vision Deficiency", *IEEE
Transactions on Visualization and Computer Graphics* 15(6), 1291–1298,
[doi:10.1109/TVCG.2009.113](https://doi.org/10.1109/TVCG.2009.113), at full severity
(protanopia, deuteranopia, tritanopia), computed with
[colour-science](https://www.colour-science.org/) 0.4.7 or later (this app runs
{colour.__version__}). The tritanopia result is an approximation, as Machado et al. say
themselves. It is a simulation for checking palettes, not what any one person sees.
"""


def color_index(i: int, family: str, n: int) -> int:
    """Which color of the palette prefecture number i gets."""
    if family == "sequential":
        return i * n // len(CODES)  # bands from north (0) to south (n - 1)
    return i % n  # neighbours get different states or categories


app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.input_select("palette", "Palette", CHOICES, selected="SEQUENTIAL_BLUE"),
        ui.input_radio_buttons(
            "view",
            "CUD check: simulated vision",
            {
                "original": "Off (original colors)",
                "protan": "Simulated protanopia",
                "deutan": "Simulated deuteranopia",
                "tritan": "Simulated tritanopia",
            },
        ),
        ui.output_ui("legend"),
        width=300,
    ),
    ui.card(
        ui.card_header(ui.output_text("title")),
        output_map("palette_map", OUTLINE, height="560px"),
        ui.output_ui("usage"),
    ),
    ui.card(ui.markdown(CUD_NOTE)),
    title="Bundled palettes",
)


def server(input, output, session):
    @reactive.calc
    def colors() -> list[str]:
        return [simulate(c, input.view()) for c in getattr(color, input.palette())]

    @render_map
    def palette_map():
        family = PALETTES[input.palette()][0]
        n = len(colors())
        fills = {code: colors()[color_index(i, family, n)] for i, code in enumerate(CODES)}
        return Map(fill_color=fills)

    @render.text
    def title():
        family = PALETTES[input.palette()][0]
        return f"{input.palette()} ({family}, {len(colors())} colors)"

    @render.ui
    def legend():
        labels = PALETTES[input.palette()][1]
        rows = [
            ui.div(
                ui.span(
                    style=f"display:inline-block;width:1.5em;height:1.5em;"
                    f"background:{c};border:1px solid lightgray;margin-right:0.5em;"
                    "vertical-align:middle;"
                ),
                f"{i}: {label}",
                style="margin-bottom:0.25em;",
            )
            for i, (c, label) in enumerate(zip(colors(), labels, strict=True))
        ]
        return ui.div(ui.strong("Colors, from index 0"), *rows)

    @render.ui
    def usage():
        name = input.palette()
        family = PALETTES[name][0]
        line = USAGE[family].format(name=name, n=len(colors()))
        return ui.pre(f"from shinymap.aes.color import {name}\n{line}")


app = App(app_ui, server)
