# Japan Prefecture Maps

The companion package `shinymapjp` has maps of Japan’s 47 prefectures, one function per style:

- `tile_grid()` draws a tile grid: one cell of the same size per prefecture, placed roughly where the prefecture is. Hokkaido, Honshu, Shikoku, Kyushu and Okinawa stand apart, like islands on a map.
- `prefectures()` draws the prefectures at their true shapes, the same map as shinymap’s [`japan` sample map](../vignettes/maps.llms.md#sample-maps).

Both use the prefecture codes `"01"` to `"47"` as region IDs, so the same data and code work on either.

On a map with true shapes, Hokkaido fills a fifth of the picture and Tokyo, Osaka and Kagawa are a few pixels wide. On the tile grid every prefecture has the same area, so a choropleth weighs them equally and small prefectures are as easy to click as large ones. Use true shapes when the geography matters, the tile grid when the values do.

``` bash
pip install shinymapjp
```

## Color prefectures by value

`tile_grid()` returns an `Outline`. Its region IDs are the prefecture codes `"01"` to `"47"` (JIS X 0401), the same as the [`japan` sample map](../vignettes/maps.llms.md#sample-maps), so data keyed by code works on both. This app colors the prefectures by population, on a log scale as in the [gallery](../gallery.llms.md) app. The labels are black, so the palette stops before its darkest blues:

``` python
import math

from shiny import App, ui
from shinymap import Map, output_map, render_map
from shinymap.aes.color import SEQUENTIAL_BLUE, scale_continuous
from shinymapjp import tile_grid

tiles = tile_grid()

# Prefecture code -> population, 2020 Census of Japan, rounded to thousands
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
}
# Stop before the darkest blues, so the black labels stay readable
colors = scale_continuous(
    {code: math.log10(n) for code, n in POPULATION.items()},
    list(POPULATION),
    palette=SEQUENTIAL_BLUE[:5],
)

app_ui = ui.page_fixed(output_map("pop_map", tiles))


def server(input, output, session):
    @render_map
    def pop_map():
        return Map(fill_color=colors)


app = App(app_ui, server)
```

![A tile grid of Japan's 47 prefectures in shades of blue, darker for more people; Tokyo, Kanagawa and Osaka are darkest; every label is readable](../images/generated/tile-grid-square.svg)

Population by prefecture on the square tile grid

## True shapes

`prefectures()` draws the same data at the prefectures’ true shapes, with Okinawa in an inset frame. Only the outline changes:

``` python
from shinymapjp import prefectures

app_ui = ui.page_fixed(output_map("pop_map", prefectures()))
```

![A map of Japan's prefectures in shades of blue, darker for more people; Tokyo, Kanagawa and Osaka are small dark patches, Hokkaido a large mid-blue one; Okinawa sits in an inset frame](../images/generated/prefectures.svg)

The same data at the prefectures’ true shapes

The true-shape map has no labels: Tokyo or Kagawa are too small for text. It is the same map as `load_sample("japan")`, so the [Maps](../vignettes/maps.llms.md#sample-maps) page applies to it too.

## Hexagons

`tile_grid("hex")` draws hexagons at the same positions, every other row shifted half a cell:

``` python
output_map("pop_map", tile_grid("hex"))
```

![The same choropleth drawn with hexagons](../images/generated/tile-grid-hex.svg)

The same data on the hexagon tile grid

## Labels on the tile grid

Each cell shows its prefecture’s name, in Japanese by default. Labels sit above the cells but do not take clicks, so clicking a label selects its prefecture in `input_map`.

``` python
tile_grid()               # 東京, 北海道, 大阪 ...
tile_grid(labels="en")    # Tokyo, Hokkaidō, Ōsaka ...
tile_grid(labels=None)    # no labels
```

Japanese labels need a font with Japanese characters. Browsers have one; a static SVG export is drawn with whatever font the viewer’s computer has.

Full names are in the metadata, as in the `japan` sample map:

``` python
tiles.metadata["names"]["en"]["28"]   # 'Hyōgo'
tiles.metadata["names"]["ja"]["28"]   # '兵庫県'
```

## Source and license

The tile grid is drawn for `shinymapjp` from cell positions; it uses no survey or map data. It is MIT licensed, like shinymap. Since it contains no survey or map data, there is no data source to credit in figures made with it.

The true shapes of `prefectures()` come from [Natural Earth](https://www.naturalearthdata.com/) 1:10m Admin 1 (public domain), as do shinymap’s other sample maps.
