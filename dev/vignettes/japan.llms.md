# Japan Maps

The companion package `shinymapjp` has maps of Japan’s 47 prefectures and of its municipalities, one function per style:

- `tile_grid()` draws a tile grid: one cell of the same size per prefecture, placed roughly where the prefecture is. Hokkaido, Honshu, Shikoku, Kyushu and Okinawa stand apart, like islands on a map.
- `prefectures()` draws the prefectures at their true shapes, the same map as shinymap’s [`japan` sample map](../vignettes/maps.llms.md#sample-maps). With `source="n03"` it draws them from the municipality data instead ([Prefectures in the same coordinates](#prefectures-in-the-same-coordinates)).
- `municipalities()` draws the cities, towns and villages (市区町村) of one prefecture or several, from the national land data N03 ([Municipalities](#municipalities)).

`tile_grid()` and `prefectures()` use the prefecture codes `"01"` to `"47"` as region IDs, so the same data and code work on either.

On a map with true shapes, Hokkaido fills a fifth of the picture and Tokyo, Osaka and Kagawa are a few pixels wide. On the tile grid every prefecture has the same area, so a choropleth weighs them equally and small prefectures are as easy to click as large ones. Use true shapes when the geography matters, the tile grid when the values do.

``` bash
pip install shinymapjp
```

## Color prefectures by value

`tile_grid()` returns an `Outline`. Its region IDs are the prefecture codes `"01"` to `"47"` (JIS X 0401), the same as the [`japan` sample map](../vignettes/maps.llms.md#sample-maps), so data keyed by code works on both. This app colors the prefectures by population, on a log scale as in the [gallery](../gallery.llms.md) app. The labels are black, so the palette stops before its darkest blues. The legend beside the map shows which blue means how many people; its labels sit at 1, 3 and 10 million on the log scale:

``` python
import math

from shiny import App, ui
from shinymap import Legend, Map, output_map, render_map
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
# The legend shows the colors pop_map draws with; its labels sit at 1, 3 and
# 10 million, placed on the same log scale
LEGEND = Legend(
    title="Population",
    labels={math.log10(n): text for n, text in [(1e6, "1M"), (3e6, "3M"), (1e7, "10M")]},
)

app_ui = ui.page_fixed(output_map("pop_map", tiles, legend=LEGEND))


def server(input, output, session):
    @render_map
    def pop_map():
        return Map(fill_color=colors)


app = App(app_ui, server)
```

![A tile grid of Japan's 47 prefectures in shades of blue, darker for more people; Tokyo, Kanagawa and Osaka are darkest; every label is readable. On the right, a legend titled Population: a strip from light to dark blue labeled 1M, 3M and 10M](../images/generated/tile-grid-square.svg)

Population by prefecture on the square tile grid

## True shapes

`prefectures()` draws the same data at the prefectures’ true shapes, with Okinawa and Kagoshima’s Amami Islands in an inset frame. Only the outline changes:

``` python
from shinymapjp import prefectures

app_ui = ui.page_fixed(output_map("pop_map", prefectures(), legend=LEGEND))
```

![A map of Japan's prefectures in shades of blue, darker for more people; Tokyo, Kanagawa and Osaka are small dark patches, Hokkaido a large mid-blue one; Okinawa sits in an inset frame; the legend is to the right of the frame](../images/generated/prefectures.svg)

The same data at the prefectures’ true shapes

The true-shape map has no labels: Tokyo or Kagawa are too small for text. It is the same map as `load_sample("japan")`, so the [Maps](../vignettes/maps.llms.md#sample-maps) page applies to it too.

## Hexagons

`tile_grid("hex")` draws hexagons at the same positions, every other row shifted half a cell:

``` python
output_map("pop_map", tile_grid("hex"), legend=LEGEND)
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

## Municipalities

`municipalities(pref)` returns the municipalities of a prefecture. Region IDs are the 5-digit 地方公共団体コード, as in e-Stat tables, and the names are in the metadata. Boundaries are as of 2026-01-01.

``` python
from shiny import App, render, ui
from shinymap import input_map
from shinymapjp import municipalities

osaka = municipalities("27")
names = osaka.metadata["names"]["ja"]  # "27128" -> "大阪市中央区"

app_ui = ui.page_fixed(
    input_map("city", osaka, mode="single"),
    ui.output_text("picked"),
)


def server(input, output, session):
    @render.text
    def picked():
        return names.get(input.city(), "Click a municipality")


app = App(app_ui, server)
```

![Osaka Prefecture divided into its 72 municipalities, with one small ward in the center of Osaka city filled in blue](../images/generated/municipalities-osaka.svg)

Osaka’s municipalities, 大阪市中央区 selected

### Several prefectures

A list of codes gives one map, joined along the borders:

``` python
kinki = municipalities(["25", "26", "27", "28", "29", "30"])  # 245 regions
```

All the maps share one coordinate system, so the viewBox of one prefecture zooms a larger map to it, for example `Map(view_box=municipalities("27").viewbox())` in a `@render_map`. Any viewBox works the same way. Units are kilometers, so this shows Kyushu’s main island, without its distant islands:

``` python
kyushu = municipalities(["40", "41", "42", "43", "44", "45", "46"])
output_map("kyushu", kyushu, view_box=(735, 1290, 270, 350))
```

![Kyushu's main island with its municipalities, each prefecture in its own color; the outlying islands to the south are cut off](../images/generated/municipalities-kyushu.svg)

Kyushu’s main island, colored by prefecture

### Prefectures in the same coordinates

`prefectures(pref, source="n03")` gives the prefectures themselves, made from the municipality data: one region per prefecture, keyed `"01"` to `"47"`. Its coordinates and borders are those of `municipalities(pref)`, so the same `view_box=` fits both, and switching between the two maps keeps everything in place:

``` python
KYUSHU = ["40", "41", "42", "43", "44", "45", "46"]
output_map("kyushu", prefectures(KYUSHU, source="n03"), view_box=(735, 1290, 270, 350))
```

![Kyushu's main island divided into its seven prefectures, each in its own color, cropped exactly like the municipality map above](../images/generated/municipalities-prefectures-kyushu.svg)

Kyushu’s main island by prefecture

`pref` and `distant_islands=` work as in `municipalities()`; `pref` left out means all 47. Without `source="n03"`, `prefectures()` is the lighter Natural Earth map, with other coordinates and no credit to show.

The prefecture borders can also be drawn over a municipality map, as thick lines. Add them to the municipality map as overlay lines, which are not clickable:

``` python
from shiny import App, render, ui
from shinymap import aes, input_map
from shinymap.outline import Outline, Regions
from shinymapjp import municipalities, prefectures

KINKI = ["25", "26", "27", "28", "29", "30"]
cities = municipalities(KINKI)
borders = prefectures(KINKI, source="n03")
lines = {f"_pref_{code}": borders.regions[code] for code in KINKI}
kinki = (
    Outline(regions=Regions({**cities.regions, **lines}), metadata=cities.metadata)
    .set_overlays(list(lines))
    .path_as_line(*lines)
)

app_ui = ui.page_fixed(
    input_map(
        "city",
        kinki,
        mode="single",
        aes=aes.ByGroup(__line=aes.Line(stroke_color="black", stroke_width=1.5)),
        height="600px",
    ),
    ui.output_text("picked"),
)


def server(input, output, session):
    @render.text
    def picked():
        return cities.metadata["names"]["ja"].get(input.city() or "", "")


app = App(app_ui, server)
```

![The 245 municipalities of the six Kinki prefectures with thin gray borders, and the prefecture borders drawn over them as thick black lines that follow the municipal borders exactly](../images/generated/municipalities-borders-kinki.svg)

Kinki’s municipalities with prefecture borders

### Prefecture, then municipalities

Click a prefecture on the left to see its municipalities on the right:

``` python
from shiny import App, req, ui
from shinymap import Map, input_map, output_map, render_map
from shinymapjp import municipalities, prefectures

app_ui = ui.page_fixed(
    ui.layout_columns(
        input_map("pref", prefectures(), mode="single"),
        output_map("cities"),
    )
)


def server(input, output, session):
    @render_map
    def cities():
        req(input.pref())
        return Map(municipalities(input.pref()))


app = App(app_ui, server)
```

`prefectures()` is a different, coarser map with its own coordinates, so its borders do not line up with the municipalities’. Here that does not matter, since the two maps are shown apart; `prefectures(source="n03")` would make them line up.

### Designated cities and Tokyo’s wards

By default each ward of a designated city (政令指定都市) is a region. `wards=` picks the level, to match the level of your table:

| `wards=` | Regions | Example |
|----|----|----|
| `"all"` (default) | Wards of designated cities, Tokyo’s special wards | `"27128"` 大阪市中央区 |
| `"special"` | Designated cities whole, Tokyo’s special wards | `"27100"` 大阪市 |
| `"none"` | Designated cities whole, Tokyo’s 23 wards as one | `"13100"` 特別区部 |

Other cities, towns and villages are regions in all three. The codes and names are e-Stat’s. `metadata["wards"]` lists the wards of each whole city, for summing ward data to the city:

``` python
osaka = municipalities("27", wards="special")   # 43 regions
osaka.metadata["wards"]["27100"]                # ['27102', '27103', ...]
```

![Osaka Prefecture with Osaka city and Sakai city each drawn as one region, without inner ward borders](../images/generated/municipalities-osaka-special.svg)

Osaka with designated cities whole

### Distant islands

Tokyo, Kagoshima and Okinawa have distant island groups: Izu and Ogasawara, Amami, Sakishima and Daito. `distant_islands=` places them:

- `"inset"` (default): each group is moved near the mainland, inside a frame.
- `"in_place"`: where they are. Tokyo’s mainland then shrinks to a corner, since Ogasawara is 1,000 km away.
- `"omit"`: their municipalities are left out.

`metadata["island_groups"]` lists the municipality codes in each group.

![Tokyo's 23 wards and Tama area, with the Izu islands and the Ogasawara islands drawn smaller in two frames to the right](../images/generated/municipalities-tokyo.svg)

Tokyo with its islands in two frames

In a map of several prefectures, only Tokyo’s groups move, to frames south of the Boso Peninsula. Kagoshima’s and Okinawa’s stay in place, between and beside their neighbors. Other islands, such as Tsushima or Yakushima, are ordinary municipalities and always stay in place.

## Source and license

The tile grid is drawn for `shinymapjp` from cell positions; it uses no survey or map data. It is MIT licensed, like shinymap. Since it contains no survey or map data, there is no data source to credit in figures made with it.

The true shapes of `prefectures()` come from [Natural Earth](https://www.naturalearthdata.com/) 1:10m Admin 1 (public domain), as do shinymap’s other sample maps.

`municipalities()` and `prefectures(source="n03")` come from 国土数値情報（行政区域データ）, 2026 edition, by the Ministry of Land, Infrastructure, Transport and Tourism, under CC BY 4.0. When you publish a map made with it, show the credit line in `outline.metadata["credit"]`:

> 「国土数値情報（行政区域データ）」（国土交通省）（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html）をもとに shinymapjp 作成（2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）

The maps are simplified for drawing, to a 200 m tolerance. Do not use them for surveying or anything that needs positional accuracy.
