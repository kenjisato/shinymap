# shinymap

Clickable shapes as Shiny for Python inputs, and maps colored by your data.

shinymap turns the regions of an SVG into a Shiny input: seats in a theater, slices of
a color wheel, rooms on a floor plan, parts of a diagram, or areas on a map. Clicking a
region selects it, and the server reads the selection like any other input. The same
shapes can also show your data, one color per region.

![Clicking seats in the seat picker](https://raw.githubusercontent.com/kenjisato/shinymap/main/docs/images/seat-picker.gif)

```python
from shiny import App, render, ui

from shinymap import Outline, input_map
from shinymap.mode import Multiple

# Four rows of eight seats: "A1" ... "D8", each a 10 x 10 square
seats = Outline.from_dict(
    {
        f"{row}{n}": f"M{12 * n} {12 * i} H{12 * n + 10} V{12 * i + 10} H{12 * n} Z"
        for i, row in enumerate("ABCD")
        for n in range(1, 9)
    }
)

app_ui = ui.page_fixed(
    ui.h3("Choose up to four seats"),
    input_map("seats", seats, mode=Multiple(max_selection=4), height="240px"),
    ui.output_text("chosen"),
)


def server(input, output, session):
    @render.text
    def chosen():
        return "Selected: " + (", ".join(sorted(input.seats())) or "none")


app = App(app_ui, server)
```

`input.seats()` is the tuple of chosen seat IDs, such as `("B4", "B5")`.

## Install

```bash
pip install shinymap
```

## What it does

- Inputs that behave like familiar controls. `mode="single"` works like radio buttons
  and gives `str | None`; `mode="multiple"` works like checkboxes and gives `tuple[str, ...]`;
  `Cycle` and `Count` step a region through states or count clicks and give
  `dict[str, int]`.
- Outputs that color regions by value: `output_map()` with `@render_map` returning
  `Map(fill_color=...)`, and color scales in `shinymap.aes.color`.
- Looks per region, group and state (base, hover, selected).
- The same picture as a static SVG with `StillLife`, for reports and slides.
- `python -m shinymap.kit.sketch` turns an SVG file into named regions and writes the
  Python code to load them.

## Learn more

- Documentation: <https://kenjisato.github.io/shinymap/>
- For AI assistants: <https://kenjisato.github.io/shinymap/llms.txt> and
  [`llms-full.txt`](https://kenjisato.github.io/shinymap/llms-full.txt)
- Example apps: [`packages/shinymap/python/examples/gallery`](https://github.com/kenjisato/shinymap/tree/main/packages/shinymap/python/examples/gallery)
- Changes: [CHANGELOG](https://github.com/kenjisato/shinymap/blob/main/CHANGELOG.md).
  shinymap is before 1.0, so a release can change the API.

shinymap is MIT licensed.

## Development

The repository holds the React components (`packages/shinymap/js`) and the Python
package (`packages/shinymap/python`). Run `make help` for the build and test commands,
and see [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow.
