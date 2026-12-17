"""Input maps with a legend: the legend's regions never reach the value (#124)."""

from shiny import App, render, ui

from shinymap import Legend, Outline, aes, input_map
from shinymap.mode import Count

OUTLINE = Outline.from_dict(
    {
        "a": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
        "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
        "_metadata": {"viewBox": "0 0 100 50"},
    }
)
COUNT = Count(aes=aes.Indexed(fill_color=["white", "gold", "tomato"]))

app_ui = ui.page_fluid(
    input_map("single", OUTLINE, mode="single", raw=True, legend=Legend()),
    input_map("count", OUTLINE, mode=COUNT, legend=Legend(title="Visits")),
    ui.output_text("values"),
)


def server(input, output, session):
    @render.text
    def values():
        return f"single={sorted(input.single().items())} count={sorted(input.count().items())}"


app = App(app_ui, server)
