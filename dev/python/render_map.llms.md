# render_map

``` python
render_map(fn=None)
```

Decorator for the server function that draws an `output_map`.

`shinymap.render_map` exports this method, bound to `default_wash`. The decorated function’s name is the output ID, and it returns a `Map`. The look comes from the `output_map` with that ID (its wash and `aes`), with the `Map`’s own `aes` and `fill_color` layered on top.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| fn | Callable \| None | The function to decorate; returns a `Map` (or `MapBuilder`). | `None` |

## Returns

| Name | Type     | Description              |
|------|----------|--------------------------|
|      | Callable | A Shiny render function. |

## Examples

``` python
from shiny import App, ui
from shinymap import Map, Outline, output_map, render_map

outline = Outline.from_dict({
    "a": "M 0 0 L 10 0 L 10 10 Z",
    "b": "M 0 0 L 0 10 L 10 10 Z",
})

app_ui = ui.page_fluid(output_map("counts", outline))

def server(input, output, session):
    @render_map
    def counts():
        return Map(fill_color={"a": "#fde68a", "b": "#f59e0b"})

app = App(app_ui, server)
```
