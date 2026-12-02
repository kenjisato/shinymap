"""Seat picker: click seats to choose up to four.

Each seat is a region drawn from a plain SVG path; no map is involved.
input.seats() is the list of chosen seat IDs, like a checkbox group.

Run: shiny run seat_picker.py
"""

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
