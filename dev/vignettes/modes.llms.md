# Selection Modes

`input_map()` turns SVG regions into a form input. The `mode` decides what a click does and what value your server receives. Internally every mode keeps a count per region (`{region_id: int}`); the mode only changes how clicks update it and how it is returned.

The pictures below use a grid of hexagons: any SVG paths work, not only maps.

## Single: a visual radio button

``` python
from shinymap import input_map

input_map("choice", outline, mode="single")      # or mode=Single()
```

![Hexagon grid with one hexagon selected](../images/generated/mode-single.svg)

Clicking a region selects it and clears the previous one. Clicking the selected region again clears it.

`input.choice()` → `"r7"`, or `None` when nothing is selected.

## Multiple: visual checkboxes

``` python
input_map("choices", outline, mode="multiple")   # or Multiple(max_selection=3)
```

![Hexagon grid with four hexagons selected](../images/generated/mode-multiple.svg)

Each click toggles one region. With `Multiple(max_selection=n)`, clicks that would select more than `n` regions are ignored.

`input.choices()` → `("r1", "r8", "r12", "r16")`

## Cycle: a fixed number of states

``` python
from shinymap import aes
from shinymap.aes.color import HUE_CYCLE_4  # gray, vermillion, yellow, blue
from shinymap.mode import Cycle

input_map(
    "status", outline,
    mode=Cycle(n=4, aes=aes.Indexed(fill_color=HUE_CYCLE_4)),
)
```

![Hexagon grid colored in four states](../images/generated/mode-cycle.svg)

Each click moves a region to the next state, `0 → 1 → 2 → 3 → 0`. `aes.Indexed` gives one color per state, which suits ratings or “not started / doing / done”. Any list of colors works; the bundled palettes are listed in [Aesthetics](../vignettes/aesthetics.llms.md#bundled-palettes).

`input.status()` → `{"r0": 0, "r1": 3, "r2": 2, ...}`

## Count: click to increment

``` python
from shinymap.aes.color import SEQUENTIAL_BLUE  # seven blues, light to dark
from shinymap.mode import Count

input_map(
    "votes", outline,
    mode=Count(aes=aes.Indexed(fill_color=SEQUENTIAL_BLUE)),
    aes=aes.Shape(stroke_color="silver", stroke_width=0.75),
)
```

![Hexagon grid shaded darker where counts are higher](../images/generated/mode-count.svg)

Each click adds one, without a cap. The color stops at the last entry of `aes.Indexed`, so with seven colors every count of 6 or more shares the darkest one. `Count(max_count=k)` stops it earlier, at entry `k`. Count 0 takes the palette’s lightest color, near white, so a gray outline keeps those regions visible on a white page.

`input.votes()` → `{"r6": 3, "r7": 5, ...}`

## Raw values

Pass `raw=True` to receive the underlying `dict[str, int]` in every mode, e.g. when you want the same processing for single and multiple selection.

## Output maps

`output_map()` shows a map without collecting input. Use `mode=Display(clickable=True)` when you still want to react to clicks: they arrive as `input.<id>_click` (or the `input_id` you pass). See [Aesthetics](../vignettes/aesthetics.llms.md) for coloring regions by value.
