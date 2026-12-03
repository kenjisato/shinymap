"""Demo of PARENT-relative aesthetics."""

from shiny import ui, App

from shinymap import aes, input_map, PARENT

from shared import DEMO_OUTLINE

ui_relative = ui.page_fixed(
    ui.card(
        ui.card_header("Relative Aesthetics with PARENT"),
        ui.p(
            "Demonstrates PARENT-relative aesthetics. "
            "Selecting adds 3 to the base stroke width (3 -> 6); hovering adds 3 to that."
        ),
        input_map(
            "base",
            DEMO_OUTLINE,
            mode="multiple",
            aes=aes.ByState(
                base=aes.Shape(stroke_width=3),
                select=aes.Shape(stroke_width=PARENT.stroke_width + 3),
                hover=aes.Shape(stroke_width=PARENT.stroke_width + 3),
            ),
        ),
    )
)

def server_relative(input):
    pass

app = App(ui_relative, server_relative)
