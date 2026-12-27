"""Prefecture population: a map of Japan colored by population.

The map is the Japan sample map that comes with shinymap; its region IDs are the
two-digit prefecture codes "01" to "47", so data keyed by code joins to it
directly. scale_continuous turns the numbers into colors, darker for more people,
on a log scale, with a legend beside the map. Display(clickable=True) makes the prefectures clickable:
input.pop_map_click() is the code of the one clicked. Population: 2020 Census of
Japan, basic complete tabulation, Statistics Bureau of Japan
(https://www.stat.go.jp/data/kokusei/2020/kekka/final.html); the prefecture table
is reprinted at https://www.mhlw.go.jp/toukei/saikin/hw/eisei/20/dl/sanko2.pdf.
Rounded to thousands.

Run: shiny run app.py
"""

import math

from shiny import App, reactive, render, ui

from shinymap import Legend, Map, output_map, render_map
from shinymap.aes.color import scale_continuous
from shinymap.mode import Display
from shinymap.outline import load_sample

japan = load_sample("japan")
NAMES_EN = japan.metadata["names"]["en"]  # "13" -> "Tokyo"
NAMES_JA = japan.metadata["names"]["ja"]  # "13" -> "東京都"

# Prefecture code -> population, 2020 Census
POPULATION = {
    "01": 5_225_000, "02": 1_238_000, "03": 1_211_000, "04": 2_302_000,
    "05": 960_000, "06": 1_068_000, "07": 1_833_000, "08": 2_867_000,
    "09": 1_933_000, "10": 1_939_000, "11": 7_345_000, "12": 6_284_000,
    "13": 14_048_000, "14": 9_237_000, "15": 2_201_000, "16": 1_035_000,
    "17": 1_133_000, "18": 767_000, "19": 810_000, "20": 2_048_000,
    "21": 1_979_000, "22": 3_633_000, "23": 7_542_000, "24": 1_770_000,
    "25": 1_414_000, "26": 2_578_000, "27": 8_838_000, "28": 5_465_000,
    "29": 1_324_000, "30": 923_000, "31": 553_000, "32": 671_000,
    "33": 1_888_000, "34": 2_800_000, "35": 1_342_000, "36": 720_000,
    "37": 950_000, "38": 1_335_000, "39": 692_000, "40": 5_135_000,
    "41": 811_000, "42": 1_312_000, "43": 1_738_000, "44": 1_124_000,
    "45": 1_070_000, "46": 1_588_000, "47": 1_467_000,
}  # fmt: skip

# Prefecture code -> fill color; the colors never change, so compute them once.
# Color by log10 of the population: Tokyo has 25 times as many people as Tottori,
# so on a linear scale every prefecture but a few would be the same pale blue.
colors = scale_continuous(
    {code: math.log10(n) for code, n in POPULATION.items()}, list(japan.main_regions())
)
# The legend reads the palette and range from the colors pop_map draws with; its
# labels sit at 1, 3 and 10 million, on the same log scale
legend = Legend(
    title="Population",
    labels={math.log10(n): text for n, text in [(1e6, "1M"), (3e6, "3M"), (1e7, "10M")]},
)

app_ui = ui.page_fixed(
    ui.h3("Population of Japan's prefectures, 2020"),
    output_map("pop_map", japan, mode=Display(clickable=True), legend=legend, height="480px"),
    ui.output_ui("about"),
)


def server(input, output, session):
    @render_map
    def pop_map():
        return Map(fill_color=colors)

    # input.pop_map_click() has no value until the first click, so keep the last one
    clicked = reactive.value(None)

    @reactive.effect
    @reactive.event(input.pop_map_click)
    def _():
        clicked.set(input.pop_map_click())

    @render.ui
    def about():
        code = clicked()
        if code is None:
            return ui.p("Click a prefecture to see its population.")
        return ui.p(f"{NAMES_EN[code]} ({NAMES_JA[code]}): {POPULATION[code]:,}")


app = App(app_ui, server)
