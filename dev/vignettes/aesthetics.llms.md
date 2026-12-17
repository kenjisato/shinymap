# Aesthetics

Aesthetics decide how regions look: fill, stroke, width, opacity. You can set them for every region at once, for a group, or for a single region, and separately for the base, hover and selected states. This page builds that up one layer at a time.

## One look for every region

Pass a single aesthetic to `aes=`. `aes.Shape` is for filled shapes, `aes.Line` for lines and `aes.Text` for text.

``` python
from shinymap import aes, input_map

input_map("region", outline, mode="single", aes=aes.Shape(fill_color="lightsteelblue"))
```

Anything you leave out keeps the library default, including the hover and selection styles.

## States: base, hover, select

`aes.ByState` sets a look per state. `select` and `hover` are drawn *on top of* the base look, so they only need the properties that change.

``` python
aes.ByState(
    base=aes.Shape(fill_color="gainsboro", stroke_color="white", stroke_width=1.5),
    hover=aes.Shape(stroke_color="black", stroke_width=2.5),
    select=aes.Shape(fill_color="royalblue", stroke_color="navy"),
)
```

![Hexagon grid, all regions in the base color](../images/generated/state-base.svg)

base

![One hexagon outlined in dark navy](../images/generated/state-hover.svg)

hover

![One hexagon filled in blue](../images/generated/state-select.svg)

select

Set a state to `None` to switch it off, e.g. `hover=None`. Values can also be relative to the base look: `hover=aes.Shape(stroke_width=PARENT.stroke_width + 1)` (`from shinymap import PARENT`).

Stroke widths are in the outline’s units (its `viewBox`), so they grow and shrink with the map. To keep a width in screen pixels whatever the map’s size, set `non_scaling_stroke=True`.

`select` and `hover` are drawn above every region, so their outline is always whole. A thick outline in `base` is not: neighboring regions share an edge, and a neighbor drawn later covers the outer half of it. Regions are drawn in the outline’s order, so to make some regions stand out, list them last in the outline, use `select`, or leave a gap between the shapes, as in the group figures below.

## Groups and regions: `aes.ByGroup`

`aes.ByGroup` assigns looks by key. A key can be a **region ID** or a **group name**. Groups are defined in the outline’s metadata:

``` python
outline = Outline.from_dict({
    "r0": ..., "r1": ..., ...,
    "_metadata": {"groups": {"north": ["r0", ..., "r9"], "south": ["r10", ..., "r19"]}},
})

aes.ByGroup(
    north=aes.Shape(fill_color="khaki"),
    south=aes.Shape(fill_color="lightblue"),
)
```

![Top half of the grid yellow, bottom half light blue](../images/generated/bygroup.svg)

Each value can itself be an `aes.ByState`, so a group can have its own hover and selection look.

## Which setting wins

When several entries apply to a region, the most specific one wins:

**region ID** › **group** › **type** (`__shape`, `__line`, `__text`) › **everything** (`__all`)

The same order applies to each state: base, select and hover.

A more specific entry only overrides the properties it sets. The rest come from the less specific entries, then from the library defaults. Here `r7` gets its fill from its own entry and its thick dark outline from the group `north`:

``` python
aes.ByGroup(
    north=aes.Shape(stroke_color="black", stroke_width=3),
    r7=aes.Shape(fill_color="lightcoral"),
)
```

A region can belong to several groups. It takes properties from all of them; where they set the same property, the group written **later** in `aes.ByGroup` wins. Below, the top two rows are `north` and the right two columns are `east`; the four hexagons in both get `east`’s outline either way, and their fill from whichever group is written last:

``` python
north = aes.Shape(fill_color="khaki")
east = aes.Shape(fill_color="lightblue", stroke_color="black", stroke_width=2.5)

aes.ByGroup(north=north, east=east)  # left: east written last
aes.ByGroup(east=east, north=north)  # right: north written last
```

![Top two rows yellow, right two columns light blue with dark outlines; the four hexagons in both are light blue with dark outlines](../images/generated/groups-east-last.svg)

`east` written last: light blue

![Same grid; the four hexagons in both groups are yellow with dark outlines](../images/generated/groups-north-last.svg)

`north` written last: yellow

A single aesthetic passed to `aes=` counts as `__all` for the element type it is written for. Each picture below adds one more specific entry:

![All hexagons gray](../images/generated/prec-1-wash.svg)

Library default

![All hexagons lavender](../images/generated/prec-2-all.svg)

`__all`

![Top half yellow, bottom half light steel blue](../images/generated/prec-3-group.svg)

\+ group `north`

![As before, with one hexagon red](../images/generated/prec-4-region.svg)

\+ region `r7`

``` python
aes.ByGroup(
    __all=aes.Shape(fill_color="lightsteelblue"),
    north=aes.Shape(fill_color="khaki"),
    r7=aes.Shape(fill_color="lightcoral"),
)
```

## Check a look before you use it: `swatches`

`swatches()` takes the same `mode=` and `aes=` as `input_map` and `output_map`, and draws a sample of each kind of region in each state. Check the look there, fix what you see, and then pass the same values to the map.

Start with the mode, kept in a variable so the map can use it later:

``` python
from shinymap import aes, swatches
from shinymap.aes.color import HUE_CYCLE_4
from shinymap.mode import Cycle

mode = Cycle(n=4, aes=aes.Indexed(fill_color=HUE_CYCLE_4))
swatches(mode)
```

![A grid of samples: columns 0 to 3; under the headings shape, line and text, a row with a mouse pointer over each sample above a row without. In the pointer row, the thin dark outline is hard to see on the blue rectangle](../images/generated/swatches-cycle-default.svg)

`swatches(mode)`: on the blue of state 3, the hover outline barely shows

Each heading is a kind of region; the samples with a mouse pointer show the hover look, the row below shows the look without it. The columns are the values the mode can take. Here the hover outline is hard to see on the blue of state 3, so make it black and thicker, and check again:

``` python
look = aes.ByState(hover=aes.Shape(stroke_color="black", stroke_width=2))
swatches(mode, aes=look)
```

![The same grid; in the pointer row every rectangle has a thick black outline](../images/generated/swatches-cycle.svg)

`swatches(mode, aes=look)`: the hover outline shows on every color. The `Indexed` colors also fill text, and lines keep the wash’s look

Once the swatches look right, give the map the same `mode` and `look`:

``` python
from shinymap import input_map

input_map("rating", outline, mode=mode, aes=look)
```

Each sample is drawn the way the map draws it, so the map looks like the swatches. The same goes for `output_map` (e.g. `mode=Display(aes=...)`), and for a custom wash: check with `wash.swatches(mode, aes=look)`, then use `wash.input_map(...)`. In Jupyter and Quarto the swatches display as a picture; `.to_svg()` gives the SVG.

## Coloring by value

`shinymap.aes.color` turns data into one color per region. Pass the result to `Map(fill_color=...)`, typically from `@render_map` so the colors follow your data (other properties set with `aes=` are kept). `scale_sequential` is for counts from a Count input: regions not in the dict count as zero and get the lightest color.

``` python
from shinymap import Map, output_map, render_map
from shinymap.aes.color import scale_sequential

output_map("result", outline)

@render_map
def result():
    colors = scale_sequential(counts, region_ids, max_count=5)
    return Map(fill_color=colors)
```

For data such as populations or ratios, use `scale_continuous`. It takes floats, maps `vmin` to the lightest color and `vmax` to the darkest, and gives regions without a value a neutral gray, so “no data” does not look like the lowest value:

``` python
from shinymap.aes.color import scale_continuous

rates = {"r0": 12.5, "r1": 48.0, "r2": None}  # r2 and regions not listed: no data
colors = scale_continuous(rates, region_ids, vmin=0, vmax=100)
```

Both return colors only for the regions in `region_ids`. When you pass your own data to `value=` or `fill_color=`, keep only the map’s regions, for example national data on a map of one region:

``` python
data = {k: v for k, v in data.items() if k in outline.regions}
```

Otherwise the map leaves out the names it does not have, and `StillLife` warns about them.

![Hexagons in light to dark blue](../images/generated/scale-sequential.svg)

`scale_sequential`: counts

![Hexagons in shades of blue, a few in gray](../images/generated/scale-continuous.svg)

`scale_continuous`: data, gray where missing

![Hexagons from red through gray to blue](../images/generated/scale-diverging.svg)

`scale_diverging`: below / above a midpoint

![Hexagons in blue, green and orange](../images/generated/scale-qualitative.svg)

`scale_qualitative`: categories

## Legends

A map colored by value needs a key. Pass `legend=Legend()` to `output_map`: the drawing grows to the right of the map and the key sits there, outside the map, so it never covers a region or an inset frame. The legend shows what the map is colored with: it reads the palette, the range and the categories from the colors of a `scale_*` function given to `fill_color=`, so you do not type them again, and its squares are drawn the way the map draws a region of that color. Each time the map is redrawn with new colors, the legend changes with them.

``` python
from shinymap import Legend, Map, output_map, render_map
from shinymap.aes.color import scale_continuous

output_map("result", outline, legend=Legend(title="Rate (%)"))

@render_map
def result():
    colors = scale_continuous(rates, region_ids, vmin=0, vmax=100)
    return Map(fill_color=colors)
```

A map colored with a plain dict of colors has no scale to show: make the colors with a `scale_*` function. Use one `scale_*` call for all the regions: a legend shows one scale, so a map with a legend and colors from two different calls raises an error.

For `scale_continuous` and `scale_sequential`, the legend is a strip from the lowest color at the bottom to the highest at the top. Its labels are the values at both ends and a few round values between. A gray “no data” square appears when some region has no value; `no_data=False` leaves it out. For `scale_diverging`, the strip runs from the low color through the middle color to the high color, and the midpoint is labeled.

To show your own labels, give `labels=` a dict from value to text; each label sits at its value on the strip. This is the way to label colors made from transformed data: for colors from `math.log10(population)`, write `labels={6: "1M", 7: "10M"}`. `side="bottom"` puts the legend below the map, with the strip running from left to right:

``` python
Legend(title="Rate", labels={0: "none", 50: "half", 100: "all"}, side="bottom")
```

![Hexagons in shades of blue with a few gray ones; on the right, a legend titled Rate (%): a strip from light to dark blue labeled 0, 25, 50, 75 and 100, and a gray square labeled no data](../images/generated/legend-continuous.svg)

`Legend(title="Rate (%)")`

![The same hexagons with the legend below: a strip from light to dark blue, left to right, labeled none, half and all](../images/generated/legend-continuous-labels.svg)

`Legend(labels={...}, side="bottom")`

For `scale_qualitative`, the legend has one square per category, in the order the categories got their colors, which is alphabetical. To show a category under another name, give `labels={"A": "Party A"}`:

``` python
parties = scale_qualitative(party_of_region, region_ids)
Map(fill_color=parties, legend=Legend(title="Party"))
```

![Hexagons in blue, orange and green with a few gray ones; on the right, a legend titled Party with a square for A, B and C and a gray square labeled no data](../images/generated/legend-qualitative.svg)

`Legend(title="Party")`

On an input map, which has no `fill_color=`, `Legend()` shows what a click does. It draws one square per value the mode can take, each looking like a region with that value. For `Cycle(n=3)` the values are 0, 1 and 2. `labels=` gives them names, in order:

``` python
mode = Cycle(n=3, aes=aes.Indexed(fill_color=["whitesmoke", "gold", "tomato"]))
input_map("visited", outline, mode,
          legend=Legend(title="Visited?", labels=["never", "want to", "been"]))
```

![Hexagons in white, gold and tomato red; on the right, a legend titled Visited? with a white square labeled never, a gold one labeled want to and a red one labeled been](../images/generated/legend-cycle.svg)

A Cycle input with its legend

For a `Count` input, the last square reads “≥ 3” when every count from 3 on looks the same. For `"single"` and `"multiple"` the squares are “not selected” and “selected”. On an `output_map` with `mode=Display(aes=aes.Indexed(...))` and no `scale_*` colors, `Legend()` shows each look of the list. A map with neither raises an error saying to use a `scale_*` function or an `aes.Indexed`. The legend is not clickable, and its squares never appear in `input.<id>()`.

The legend’s size follows the map’s, so the same call gives the same proportions on a map of a city and on a map of the world. Long labels make the added area wider. Its squares and labels are part of the drawing, named `_legend_box_0`, `_legend_label_0` and so on (with more `_` in front if your outline already uses such IDs, so yours stay as they are).

## Bundled palettes

`shinymap.aes.color` also has ready-made lists of colors. Pass one as `palette=` to a scale, or as `fill_color=` to `aes.Indexed` for a Cycle or Count input:

``` python
from shinymap import aes
from shinymap.aes.color import LIKERT_5, SEQUENTIAL_ORANGE, scale_sequential
from shinymap.mode import Cycle

colors = scale_sequential(counts, region_ids, palette=SEQUENTIAL_ORANGE)
mode = Cycle(n=5, aes=aes.Indexed(fill_color=LIKERT_5))
```

A palette is used from its first color: state or count 0 takes `palette[0]`, and the order reads naturally (light to dark, disagree to agree). Which state a region starts in is part of your study’s design: set it with the input’s `value=`.

All of them follow Color Universal Design (CUD): no two colors differ only by red versus green, and the ordered palettes get darker at every step. `QUALITATIVE` and `HUE_CYCLE_4` use the Okabe–Ito colors; the sequential palettes, `SENTIMENT_3`, `LIKERT_5` and `PRIORITY_5` come from R’s `hcl.colors()`.

| Palette | Colors | For |
|----|----|----|
| `QUALITATIVE` | ![Orange, sky blue, bluish green, yellow, blue, vermillion, reddish purple](../images/generated/palette-qualitative.svg) | categories; the default of `scale_qualitative` |
| `SEQUENTIAL_BLUE` | ![Seven blues, near white to dark navy](../images/generated/palette-sequential-blue.svg) | counts and data; the default of `scale_sequential` and `scale_continuous` |
| `SEQUENTIAL_GREEN` | ![Seven greens, light to dark](../images/generated/palette-sequential-green.svg) | counts and data |
| `SEQUENTIAL_ORANGE` | ![Seven oranges, light to dark](../images/generated/palette-sequential-orange.svg) | counts and data |
| `BINARY_TOGGLE` | ![Light gray, blue](../images/generated/palette-binary-toggle.svg) | off / on |
| `BINARY_GREEN` | ![Light gray, green](../images/generated/palette-binary-green.svg) | off / on |
| `BINARY_RED` | ![Light gray, red](../images/generated/palette-binary-red.svg) | off / on |
| `HUE_CYCLE_4` | ![Light gray, vermillion, yellow, blue](../images/generated/palette-hue-cycle-4.svg) | unrated / bad / okay / good |
| `SENTIMENT_3` | ![Red, light gray, blue](../images/generated/palette-sentiment-3.svg) | negative / neutral / positive |
| `PRIORITY_5` | ![Light gray, then light orange to dark red](../images/generated/palette-priority-5.svg) | none / low / medium / high / critical |
| `LIKERT_5` | ![Red, pink, light gray, light blue, blue](../images/generated/palette-likert-5.svg) | strongly disagree … strongly agree |

The example app `examples/app_palettes.py` shows each palette on a map of Japan. To check that a palette reads well for everyone, the app can also recolor the map with simulated protanopia, deuteranopia and tritanopia. The simulation follows Machado, Oliveira & Fernandes (2009), “A Physiologically-based Model for Simulation of Color Vision Deficiency”, *IEEE Transactions on Visualization and Computer Graphics* 15(6), 1291–1298, [doi:10.1109/TVCG.2009.113](https://doi.org/10.1109/TVCG.2009.113), at full severity, computed with [colour-science](https://www.colour-science.org/) 0.4.7 or later (installed with the `demo` extra). The tritanopia result is an approximation, as Machado et al. say themselves. It is a simulation for checking palettes, not what any one person sees.

## Selecting on a map colored by data

A region that is selected takes the `select` look, and the default one has its own fill: the data color of a selected region is hidden. A `select` that leaves out `fill_color` takes the select fill of a less specific entry or of the wash, not the region’s base. To keep the data color, give each region a `select` look with its own color. `ByState` per region does this, and the selection then shows as an outline:

``` python
from shinymap import aes

keep_color = aes.ByGroup(**{
    rid: aes.ByState(
        base=aes.Shape(fill_color=c),
        select=aes.Shape(fill_color=c, stroke_color="black", stroke_width=3),
    )
    for rid, c in colors.items()  # colors from a scale, as above
})
```

The same `aes` works for an input and for an output; which to use depends on where the selection should live:

``` python
# input_map: the selection is input.picked(), a tuple of region IDs
input_map("picked", outline, mode="multiple", aes=keep_color)

# output_map: clicks arrive as input.chosen_click(); the server keeps the selection
output_map("chosen", outline, mode=Display(clickable=True), aes=keep_color)

picked = reactive.value(frozenset())

@reactive.effect
@reactive.event(input.chosen_click)
def _():
    picked.set(picked() ^ {input.chosen_click()})  # each click toggles

@render_map
def chosen():
    return Map(value={rid: 1 for rid in picked()})
```

|  | `input_map` | `output_map` with clicks |
|----|----|----|
| Selection | `input.<id>()`; the mode toggles, caps (`max_selection`) and steps it | a `reactive.value` you update on each click |
| A click is drawn | at once, in the browser | after the server renders the map again |
| Colors change later | no: they are set when the page is built | each time `@render_map` runs, e.g. from a slider |

Choose `input_map` when the colors are fixed and choosing is the point; choose `output_map` when the colors follow other inputs or the selection follows your own rule. `examples/app_colored_selection.py` shows both side by side.

## Where to set aesthetics

- `input_map(..., aes=...)` and `output_map(..., aes=...)` set the look when the page is built.
- `Map(aes=...)` returned from `@render_map` is layered on top of `output_map()`’s look each time it renders. Properties it does not set are kept.
- A wash sets the look of every map made from it (`wc.input_map`, `wc.output_map`, `wc.render_map`). See the next section.

The library defaults are themselves a wash, `shinymap.default_wash`; `input_map` and friends are its methods.

## Your own wash

To give every map in an app the same look, make a wash once and use its methods. There are two ways to start.

`default_wash.glaze(...)` starts from the default look and changes only what you pass. In watercolor, a glaze is a transparent layer painted over a dried wash: what you paint changes, and the wash shows through everywhere else. Selected and hovered regions keep the default look unless you set `select=` or `hover=`:

``` python
from shinymap import aes, default_wash

wc = default_wash.glaze(shape=aes.Shape(fill_color="aliceblue"))
wc.input_map("region", outline, mode="single")
```

`Wash(...)` starts blank: only what you set has a look. If you leave out `select=`, a selected region looks like the others; if you leave out `hover=`, nothing changes on hover. Set every state you want to see:

``` python
from shinymap import Wash, aes

wc = Wash(
    shape=aes.ByState(
        base=aes.Shape(fill_color="aliceblue", stroke_color="steelblue"),
        select=aes.Shape(fill_color="lightskyblue"),
        hover=aes.Shape(stroke_color="black", stroke_width=2),
    ),
)
```

To check a wash before you use it, draw its swatches with `wc.swatches()` (see [Check a look before you use it](#check-a-look-before-you-use-it-swatches)). Here are the two ways to start, with the same one color:

``` python
Wash(shape=aes.Shape(fill_color="aliceblue")).swatches("single")
default_wash.glaze(shape=aes.Shape(fill_color="aliceblue")).swatches("single")
```

![Swatches with columns not selected and selected; every shape is pale blue with the same thin dark border, with or without the mouse pointer](../images/generated/swatches-wash-blank.svg)

`Wash(...)`: selected and hovered samples look like the others

![The same swatches; the selected shape is light blue with a dark blue border, and samples under the mouse pointer have a darker, thicker border](../images/generated/swatches-wash-glaze.svg)

`default_wash.glaze(...)`: the default selection and hover looks are kept

In both, a property no one sets (a border width, say) is drawn with a plain built-in value. With `default_wash.glaze(...)`, the default wash fills it first.

## Static pictures

`StillLife` draws a map as a static SVG, for a report, a slide or a thumbnail. Give it the same `Map(...)` you return from `@render_map`, with `map_id=` naming the `output_map()`: the picture uses that output’s outline, mode, wash and `aes`, and matches what the browser shows.

``` python
from shiny import render, ui
from shinymap import Map, StillLife, output_map, render_map

output_map("result", outline, aes=...)

@render_map
def result():
    return Map(fill_color=colors)

@render.ui
def snapshot():  # the same map, as a static SVG
    return ui.HTML(StillLife(Map(fill_color=colors), map_id="result").to_svg(fit=True))
```

![Hexagon grid in shades of blue with two gray cells; the top two rows have dark outlines](../images/generated/still-from-map.svg)

`StillLife(Map(fill_color=colors), map_id="result")` with `output_map(..., aes=aes.ByGroup(north=aes.Shape(stroke_color="black")))`: the colors come from `Map()`, the dark outlines of the `north` group from `output_map()`

The example app `examples/app_stilllife.py` shows the live map and its `StillLife` side by side, with a download button.

Outside an app, pass the outline to `Map()`. The picture uses `default_wash`, or the wash you give with `wash=`:

``` python
StillLife(Map(outline, fill_color=colors)).to_svg("map.svg")
StillLife(Map(outline, value={"r7": 1}), wash=wc).to_svg("selected.svg")
```
