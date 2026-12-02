"""Floor plan: click a room to step it through free, in use and cleaning.

Rooms are rectangles drawn as SVG paths; their names are text in the annotation
layer, drawn on top and not clickable. Cycle(n=3) moves a room to its next state
on each click, and input.rooms() maps every room to its state number.

Run: shiny run app.py
"""

from shiny import App, render, ui

from shinymap import Outline, aes, input_map
from shinymap.mode import Cycle

# Room ID -> (name, x, y, width, height)
ROOMS = {
    "lobby": ("Lobby", 0, 0, 120, 90),
    "office_a": ("Office A", 120, 0, 90, 90),
    "office_b": ("Office B", 210, 0, 90, 90),
    "kitchen": ("Kitchen", 0, 90, 90, 110),
    "meeting": ("Meeting", 90, 90, 120, 110),
    "storage": ("Storage", 210, 90, 90, 110),
}
STATES = ["free", "in use", "cleaning"]
STATE_COLORS = ["#dcfce7", "#fca5a5", "#fde68a"]  # one fill per state

plan = Outline.from_dict(
    {
        **{
            rid: f"M{x} {y} H{x + w} V{y + h} H{x} Z"
            for rid, (_, x, y, w, h) in ROOMS.items()
        },
        "_labels": [
            {
                "type": "text",
                "x": x + w / 2,
                "y": y + h / 2,
                "text": name,
                "text_anchor": "middle",
                "dominant_baseline": "middle",
                "font_size": 14,
                "font_family": "sans-serif",
            }
            for name, x, y, w, h in ROOMS.values()
        ],
        "_metadata": {"viewBox": "-2 -2 304 204", "groups": {"rooms": list(ROOMS)}},
    }
).move_layer("annotation", "_labels")

# One fill per state for the rooms only, so the labels keep their own color
mode = Cycle(n=len(STATES), aes=aes.ByGroup(rooms=aes.Indexed(fill_color=STATE_COLORS)))
labels_aes = aes.ByGroup(_labels=aes.Text(fill_color="#1e293b", stroke_color=None))

app_ui = ui.page_fixed(
    ui.h3("Click a room to change its state"),
    input_map("rooms", plan, mode=mode, aes=labels_aes, height="320px"),
    ui.output_ui("status"),
)


def server(input, output, session):
    @render.ui
    def status():
        states = input.rooms() or {}
        rows = [
            ui.tags.tr(ui.tags.td(name), ui.tags.td(STATES[states.get(rid, 0)]))
            for rid, (name, *_) in ROOMS.items()
        ]
        return ui.tags.table(
            ui.tags.thead(ui.tags.tr(ui.tags.th("Room"), ui.tags.th("State"))),
            ui.tags.tbody(*rows),
            class_="table table-sm w-auto",
        )


app = App(app_ui, server)
