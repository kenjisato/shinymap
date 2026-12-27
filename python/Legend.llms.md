# Legend

``` python
Legend(title=None, labels=None, no_data=True, side='right')
```

A key beside the map: a square for each color, with its label.

Pass it as `legend=` to `input_map`, `output_map`, `Map` or a wash’s `build()` (`default_wash.build()`). The drawing grows on one side, and the legend sits there, outside the map, so it never covers a region, an inset or a frame. Its squares are drawn the way the map draws a region of that color, and its size follows the map’s, so it looks the same on any map.

The legend shows what the map is colored with. Color the map with a `scale_*` function, `fill_color=scale_continuous(...)`, and the legend reads the palette, range and categories from those colors, at every redraw:

- `scale_continuous`, `scale_sequential`: a strip of the palette, low at the bottom (on the left with `side="bottom"`), with the values at its ends and a few round values between.
- `scale_diverging`: the same strip from the low color through the middle color to the high color, with the midpoint labeled.
- `scale_qualitative`: one square per category, in the order `scale_qualitative` assigns the colors (names alphabetically, numbers by value).

When some region has no value or category, a separate “no data” square shows its color.

When the map has no `scale_*` colors, `Legend()` shows what a click does on an input map instead: one square per value the mode can take, each drawn as a region with that value. For `Cycle(n=3)`: 0, 1, 2. For `Count`: 0, 1, … up to the last look, labeled “≥ k” because every higher count looks the same. For `"single"` and `"multiple"`: not selected, selected. On `output_map` it needs a `Display(aes=aes.Indexed(...))` mode, and shows each of its looks.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| title | str \| None | A line above the legend. | `None` |
| labels | LegendLabels \| None | Your own labels. For a strip, `{value: text}`: the labels go at those values in place of the default ones, for example `{6: "1M", 7: "10M"}` when the colors come from the log of the values. For categories, `{category: text}`: a name to show for a category, keyed as the category was given (`{1: "Party A"}` for category 1). For a mode, a list of names for the values in order, e.g. `["never", "want to", "been"]` for `Cycle(n=3)`. | `None` |
| no_data | bool | Show the “no data” square when some region has no value. | `True` |
| side | Literal\['right', 'bottom'\] | Where the legend goes: `"right"` of the map, or `"bottom"`. | `'right'` |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | If `side` is neither `"right"` nor `"bottom"`. When the map is drawn: if it has neither colors from a `scale_*` function nor a mode with looks to show (`Display` without `aes.Indexed`), or `labels` does not fit what it shows. |

## Examples

``` pycon
>>> from shinymap import Legend, Map, Outline, StillLife
>>> from shinymap.aes.color import scale_continuous
>>> outline = Outline.from_dict({
...     "a": "M 0 0 L 10 0 L 10 10 Z",
...     "b": "M 0 0 L 0 10 L 10 10 Z",
... })
>>> colors = scale_continuous({"a": 1.5, "b": 4.5}, ["a", "b"])
>>> pic = StillLife(Map(outline, fill_color=colors, legend=Legend(title="Rate")))
>>> pic.aes("_legend_box_0")["fill_color"] == colors["b"]  # top square: the highest
True

A key for a Cycle input:

>>> from shinymap import aes, input_map
>>> from shinymap.mode import Cycle
>>> mode = Cycle(n=3, aes=aes.Indexed(fill_color=["white", "gold", "tomato"]))
>>> _ = input_map("plan", outline, mode, legend=Legend(labels=["never", "want to", "been"]))
```
