# Getting Started

This guide walks you through creating your first interactive map with shinymap.

## Installation

``` bash
pip install shinymap
```

Or with uv:

``` bash
uv add shinymap
```

## Basic Example

``` python
from shiny import App, render, ui
from shinymap import input_map, output_map, render_map, Map
from shinymap.outline import Outline

# Define a simple outline
OUTLINE = Outline.from_dict({
    "region_a": [{"type": "rect", "x": 10, "y": 10, "width": 30, "height": 30}],
    "region_b": [{"type": "rect", "x": 50, "y": 10, "width": 30, "height": 30}],
    "region_c": [{"type": "rect", "x": 30, "y": 50, "width": 30, "height": 30}],
    "_metadata": {"viewBox": "0 0 100 100"},
})

app_ui = ui.page_fluid(
    ui.h2("My First Map"),
    input_map("selection", OUTLINE, mode="single"),
    ui.output_text("selected"),
)

def server(input, output, session):
    @render.text
    def selected():
        return f"Selected: {input.selection()}"

app = App(app_ui, server)
```

Run it with `shiny run app.py`. The three squares are the regions; the map works like a set of radio buttons:

![Three gray squares](../images/generated/gs-before.svg)

Start: nothing selected

![The top-right square with a darker border](../images/generated/gs-hover.svg)

Pointer over `region_b`

![The top-right square filled in light blue](../images/generated/gs-after.svg)

After clicking `region_b`

After the click, `input.selection()` is `"region_b"` and the text below the map reads “Selected: region_b”.

## Next Steps

- [Selection modes](../vignettes/modes.llms.md): single, multiple, cycle and count, and what each returns
- [Aesthetics](../vignettes/aesthetics.llms.md): colors per state, per group and per region, and coloring by value
- [Layers and lines](../vignettes/layers.llms.md): backgrounds, borders and lines drawn above or below the regions
- Prepare your own SVG with `python -m shinymap.kit.sketch -f map.svg`
- The [Python API reference](../python/index.llms.md) lists every function and class
- Runnable examples live in [`packages/shinymap/python/examples/`](https://github.com/kenjisato/shinymap/tree/main/packages/shinymap/python/examples)
