"""The bundled palettes on a map: pick one and the map is recolored at once.

Every color of the chosen palette is on the map: sequential palettes run from
count 0 in the north to the highest count in the south, the others repeat their
states or categories from prefecture to prefecture. "CUD check" shows the same
map as seen with protanopia, deuteranopia or tritanopia (simulation by Machado,
Oliveira & Fernandes 2009), so you can see that the palettes follow Color
Universal Design (CUD).

Run:
    uv run shiny run packages/shinymap/python/examples/app_palettes.py
"""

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

# Machado, Oliveira & Fernandes (2009), full severity, applied to linear RGB
SIMULATION = {
    "protan": [
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281, 0.099216],
        [-0.003882, -0.048116, 1.051998],
    ],
    "deutan": [
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881],
    ],
    "tritan": [
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809, 0.147602],
        [0.004733, 0.691367, 0.303900],
    ],
}


def simulate(hex_color: str, view: str) -> str:
    """The color as seen with the given color-vision type ("normal" returns it)."""
    if view == "normal":
        return hex_color
    srgb = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    out = []
    for row in SIMULATION[view]:
        c = min(1.0, max(0.0, sum(m * v for m, v in zip(row, linear, strict=True))))
        c = c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(round(c * 255))
    return "#{:02x}{:02x}{:02x}".format(*out)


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
            "CUD check: seen with",
            {
                "normal": "Normal color vision",
                "protan": "Protanopia",
                "deutan": "Deuteranopia",
                "tritan": "Tritanopia",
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
