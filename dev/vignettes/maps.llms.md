# Maps

shinymap draws any SVG outline. This page covers two ways to get one: the sample maps that ship with the package, and a map you make from your own boundary data.

## Sample maps

`load_sample()` returns an `Outline` for one of three maps: `"world"`, `"us_states"` and `"japan"`. They are bundled with the package, so they work offline, and you can use them in your own apps within the limits below.

``` python
from shiny import App, ui
from shinymap import input_map
from shinymap.outline import load_sample

app_ui = ui.page_fluid(input_map("state", load_sample("us_states"), mode="single"))
app = App(app_ui, None)
```

![A map of the United States with Alaska and Hawaii in frames below the lower 48; Texas is filled in light blue](../images/generated/maps-us-states.svg)

Clicking Texas in `us_states`

| Map           | Regions          | Region IDs                          |
|---------------|------------------|-------------------------------------|
| `"world"`     | 176 countries    | ISO 3166-1 alpha-3, such as `"JPN"` |
| `"us_states"` | 50 states and DC | USPS, such as `"TX"`                |
| `"japan"`     | 47 prefectures   | JIS X 0401, `"01"` to `"47"`        |

Each call returns a new `Outline`, so you can change it freely.

For Japan’s prefectures as equal cells (a tile grid) and its municipalities, see [Japan Maps](../vignettes/japan.llms.md).

### Color regions by value

Join your data to the map by region ID, then turn the values into colors with `scale_continuous` (see [Aesthetics](../vignettes/aesthetics.llms.md#coloring-by-value)). Countries without a value get a neutral gray.

``` python
from shinymap import Map, output_map, render_map
from shinymap.aes.color import scale_continuous
from shinymap.outline import load_sample

world = load_sample("world")
region_ids = list(world.main_regions())
gdp_index = {  # keyed by ISO code
    "USA": 80, "CHN": 62, "IND": 35, "BRA": 28, "DEU": 55, "JPN": 48, "AUS": 20,
}

output_map("result", world)

@render_map
def result():
    colors = scale_continuous(gdp_index, region_ids, vmin=0, vmax=100)
    return Map(fill_color=colors)
```

`@render_map` fills the `output_map()` with the same ID: the function’s name is the output ID, and the UI needs an `output_map()` with that ID.

![A world map; the United States, China, India, Brazil, Germany, Japan and Australia are blue, the rest gray](../images/generated/maps-world-choropleth.svg)

A world map with seven countries in shades of blue (made-up values)

### Names

`outline.metadata["names"]` maps language to `{region_id: name}`. Every map has `"en"`; `japan` also has `"ja"`.

``` python
japan = load_sample("japan")
japan.metadata["names"]["en"]["13"]   # 'Tokyo'
japan.metadata["names"]["ja"]["13"]   # '東京都'
```

### Frames around Alaska, Hawaii and Okinawa

`us_states` and `japan` draw Alaska, Hawaii and Okinawa in frames, so they fit in the picture. Okinawa’s frame also holds the Amami Islands, which are part of Kagoshima (`"46"`). The frames are an overlay region named `_inset_frames`, not a clickable region. To drop them, move them to the hidden layer:

``` python
outline = load_sample("us_states").move_layer("hidden", "_inset_frames")
```

### Switching the map

The outline and the mode are part of `output_map()`, on the UI side. To change them while the app runs, build `output_map()` in `@render.ui` and place it with `ui.output_ui()`, which holds UI that the server builds. The map redraws each time `@render.ui` runs.

``` python
from shiny import App, render, ui
from shinymap import Map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import load_sample

OUTLINES = {"japan": load_sample("japan"), "us_states": load_sample("us_states")}
HIGHLIGHT = {"13": "tomato", "27": "gold", "CA": "steelblue", "NY": "plum"}

app_ui = ui.page_fluid(
    ui.input_radio_buttons("which", "Map", {"japan": "Japan", "us_states": "US states"}),
    ui.output_ui("map_slot"),
)


def server(input, output, session):
    @render.ui
    def map_slot():
        return output_map("result", OUTLINES[input.which()], mode=Display(clickable=True))

    @render_map
    def result():
        outline = OUTLINES[input.which()]
        fill = {k: v for k, v in HIGHLIGHT.items() if k in outline.regions}
        return Map(fill_color=fill)


app = App(app_ui, server)
```

The data passed to `Map()` follows the chosen map. Pick it by the same input, or, as here, keep only the regions the map has before passing it.

Each session keeps the map it chose, also on a server that runs many sessions in one process. To change only colors or values, keep `output_map()` where it is and return a different `Map()` from `@render_map`. The full app is `examples/app_switch_outline.py`.

### Sources and limits

The maps come from [Natural Earth](https://www.naturalearthdata.com/) 5.1.1 (public domain), simplified and projected: `world` is Equal Earth, `us_states` is Albers USA, `japan` is transverse Mercator. The shapes are schematic, not survey-grade, and borders follow Natural Earth’s de facto conventions. Antarctica is not on the world map.

- `CYN` (Northern Cyprus) and `SOL` (Somaliland) have no ISO code, and `XKX` (Kosovo) uses the widely used user-assigned code. All other IDs are ISO 3166-1 alpha-3.
- The 1:110m data leaves out small countries and territories, such as Singapore, Malta, Monaco, the Maldives and Hong Kong. If your data has them, they are not on the map.

The full list is in `NOTICE.md` in the package’s `outline/sample/` directory.

## Your own map

shinymap does not read GeoJSON or shapefiles and does not project coordinates: it draws SVG paths. [mapshaper](https://mapshaper.org) turns boundary data into an SVG whose shapes carry an ID, and runs in the browser, so there is nothing to install.

1.  Open [mapshaper.org](https://mapshaper.org) and import your GeoJSON or shapefile.
2.  Open the console and project to a flat map. For coloring by value, use an equal-area projection so sizes stay honest: `-proj +proj=eqearth` (Equal Earth, as in the world sample map) works anywhere. For a single country, a local projection keeps shapes familiar, e.g. `-proj +proj=tmerc +lon_0=137` for Japan. Avoid Web Mercator (`EPSG:3857`), which inflates high latitudes.
3.  Simplify with `-simplify 10% keep-shapes`. `keep-shapes` stops small regions from disappearing. Then run `-clean` to repair slivers and overlaps.
4.  Pick the property that holds your region IDs (below, `code`).
5.  Export as SVG with the option `id-field=code`. Each shape’s `id` is then that property.

The same steps on the command line (`npm install -g mapshaper`):

``` bash
mapshaper regions.geojson \
  -proj +proj=eqearth \
  -simplify 10% keep-shapes \
  -clean \
  -o regions.svg id-field=code
```

Then load the SVG and use it like any outline:

``` python
from shinymap import input_map
from shinymap.outline import Outline

outline = Outline.from_svg("regions.svg")
input_map("region", outline, mode="single")
```

Region IDs are the `id` of each SVG element, so the property you choose must be unique per region.

### Duplicate id error

If a region is made of several features (an island chain, say) they all get the same `id`, and `Outline.from_svg()` stops:

``` text
ValueError: Duplicate id 'BBB' in SVG file regions.svg
```

Merge the features that share an ID before exporting, by dissolving on the ID field:

``` bash
mapshaper regions.geojson \
  -proj +proj=eqearth \
  -simplify 10% keep-shapes \
  -clean \
  -dissolve code \
  -o regions.svg id-field=code
```

In the browser, run `-dissolve code` in the console before exporting.

### Features without an ID

An SVG element with no `id` is not an error: `Outline.from_svg()` gives it an automatic id such as `path_1` (auto ids skip any id the SVG already uses, so they never collide with yours). mapshaper leaves out `id` when the ID field is an empty string, and writes the text `undefined` when the feature does not have the field at all. Either way the region gets an id you did not choose, so fill or drop those features before exporting:

``` bash
# give them a value ...
mapshaper regions.geojson -each 'if (!code) code = "unknown"' -o regions.svg id-field=code
# ... or drop them
mapshaper regions.geojson -filter '!!code' -o regions.svg id-field=code
```

Several features filled with the same value trip the duplicate id error above, so give each its own value or dissolve them.
