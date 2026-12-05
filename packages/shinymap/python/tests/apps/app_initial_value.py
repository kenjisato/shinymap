"""An input_map's initial selection reaches the server before any click (#147)."""

from shiny import App, render, ui

from shinymap import Outline, input_map
from shinymap.mode import Count, Multiple, Single

OUTLINE = Outline.from_dict(
    {
        "a": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
        "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
        "_metadata": {"viewBox": "0 0 100 50"},
    }
)

app_ui = ui.page_fluid(
    input_map("multi", OUTLINE, mode=Multiple(selected=["a"])),
    input_map("single", OUTLINE, mode=Single(selected="b")),
    input_map("count", OUTLINE, mode=Count(values={"a": 2})),
    input_map("value", OUTLINE, mode="multiple", value={"b": 1}),
    ui.output_text("values"),
)


def server(input, output, session):
    @render.text
    def values():
        return (
            f"multi={input.multi()} single={input.single()} "
            f"count={input.count()} value={input.value()}"
        )


app = App(app_ui, server)
