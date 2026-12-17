# swatches

``` python
swatches(mode='multiple', *, aes=MISSING)
```

Check the look of a map before you use it.

Takes the `mode=` and `aes=` you are about to give `input_map` / `output_map` and draws a sample of each kind of region (shape, line, text) in each state: the hovered look (samples with a mouse pointer) above the look without hover, in a column per value the mode can take (not selected / selected; each `Count` or `Cycle` value; each `Display` index). Each sample is drawn by `StillLife`, so the map looks the same. Once the swatches look right, pass the same `mode` and `aes` to the map.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| mode | ModeType \| Display | The map’s mode. `Count` shows 0 … k−1 and “≥ k”, where k is `max_count` or the last `Indexed` entry (1 without one): from k on, every count looks the same. A legend shows the same values. | `'multiple'` |
| aes | AesParam | The map’s `aes`. | `MISSING` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | 'Swatches' | `Swatches`: displays in Jupyter and Quarto; `to_svg()` gives the SVG. |

## Examples

``` pycon
>>> from shinymap import aes, input_map, swatches
>>> from shinymap.mode import Cycle
>>> from shinymap.aes.color import HUE_CYCLE_4
>>> mode = Cycle(n=4, aes=aes.Indexed(fill_color=HUE_CYCLE_4))
>>> look = aes.ByState(hover=aes.Shape(stroke_color="black", stroke_width=2))
>>> sw = swatches(mode, aes=look)  # check: displays in Jupyter and Quarto
>>> sw.to_svg().startswith("<svg")
True
>>> # then use the same mode and look:
>>> # input_map("rating", outline, mode=mode, aes=look)
```
