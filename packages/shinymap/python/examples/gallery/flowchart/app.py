"""Flowchart: a process that shows where you are, and explains each step.

The boxes are an output_map: the server colors them with @render_map, steps done
in green, the current step in blue, steps ahead in gray. Back and Next move the
current step. Display(clickable=True) also makes the boxes clickable:
input.chart_click() is the ID of the box clicked.

Run: shiny run app.py
"""

from shiny import App, reactive, render, ui

from shinymap import Map, Outline, aes, output_map, render_map
from shinymap.mode import Display

# Step ID -> (label, description)
STEPS = {
    "collect": ("Collect", "Gather the raw data: files, a survey, an API."),
    "clean": ("Clean", "Fix types, drop duplicates, decide what to do with gaps."),
    "explore": ("Explore", "Plot and summarize to see what the data can answer."),
    "model": ("Model", "Fit a model that answers the question."),
    "report": ("Report", "Write up the answer with the figures that support it."),
}
IDS = list(STEPS)
W, H, GAP = 80, 40, 30  # box size and the space for an arrow between boxes
MID = H / 2


def box_x(i: int) -> int:
    return i * (W + GAP)


chart = (
    Outline.from_dict(
        {
            **{rid: f"M{box_x(i)} 0 h{W} v{H} h{-W} Z" for i, rid in enumerate(IDS)},
            # Arrows between boxes: a shaft (line) and a head (triangle)
            "_shafts": [
                {"type": "line", "x1": box_x(i) - GAP + 4, "y1": MID, "x2": box_x(i) - 8, "y2": MID}
                for i in range(1, len(IDS))
            ],
            "_heads": [
                {"type": "polygon", "points": [x - 9, MID - 4, x - 1, MID, x - 9, MID + 4]}
                for x in (box_x(i) for i in range(1, len(IDS)))
            ],
            "_labels": [
                {
                    "type": "text",
                    "x": box_x(i) + W / 2,
                    "y": MID,
                    "text": label,
                    "text_anchor": "middle",
                    "dominant_baseline": "middle",
                    "font_size": 12,
                    "font_family": "sans-serif",
                }
                for i, (label, _) in enumerate(STEPS.values())
            ],
            "_metadata": {"viewBox": f"-2 -2 {box_x(len(IDS)) - GAP + 4} {H + 4}"},
        }
    )
    .move_layer("overlay", "_shafts", "_heads")
    .move_layer("annotation", "_labels")
)

chart_aes = aes.ByGroup(
    _shafts=aes.Line(stroke_color="slategray", stroke_width=1.5),
    _heads=aes.Shape(fill_color="slategray", stroke_color="slategray"),
    _labels=aes.Text(fill_color="black", stroke_color=None),
)


def step_colors(current: int) -> dict[str, str]:
    """Fill per step: done green, current blue, ahead gray."""
    return {
        rid: "palegreen" if i < current else "lightskyblue" if i == current else "gainsboro"
        for i, rid in enumerate(IDS)
    }


app_ui = ui.page_fixed(
    ui.h3("Data analysis, step by step"),
    output_map("chart", chart, mode=Display(clickable=True), aes=chart_aes, height="160px"),
    ui.input_action_button("back", "Back"),
    ui.input_action_button("next", "Next"),
    ui.output_text("step", inline=True),
    ui.output_ui("about"),
)


def server(input, output, session):
    current = reactive.value(0)

    @reactive.effect
    @reactive.event(input.back)
    def _():
        current.set(max(current() - 1, 0))

    @reactive.effect
    @reactive.event(input.next)
    def _():
        current.set(min(current() + 1, len(IDS) - 1))

    @render_map
    def chart():
        return Map(fill_color=step_colors(current()))

    @render.text
    def step():
        return f"Step {current() + 1} of {len(IDS)}: {STEPS[IDS[current()]][0]}"

    # input.chart_click() has no value until the first click, so keep the last one
    clicked = reactive.value(None)

    @reactive.effect
    @reactive.event(input.chart_click)
    def _():
        clicked.set(input.chart_click())

    @render.ui
    def about():
        if clicked() not in STEPS:
            return ui.p("Click a step to read about it.")
        label, description = STEPS[clicked()]
        return ui.p(ui.strong(label), ": ", description)


app = App(app_ui, server)
