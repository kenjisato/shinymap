from shiny import App, ui

from shinymap import aes, input_map

from shared import DEMO_OUTLINE, TOOLTIPS

# Default Hover -----

_ui_default = ui.card(
    ui.card_header("Default Hover"),
    ui.p("Without aes parameter, the library default is used (stroke_width +1)."),
    ui.div(
        input_map(
            "default_hover",
            DEMO_OUTLINE,
            mode="multiple",
            # aes not specified - uses library default
        ),
    ),
)

# Disabled Hover -----

_ui_no_hover = ui.card(
    ui.card_header("Disabled Hover"),
    ui.p("With hover=None in ByState, hover effect is explicitly disabled."),
    ui.div(
        input_map(
            "no_hover",
            DEMO_OUTLINE,
            mode="multiple",
            aes=aes.ByState(hover=None),  # Explicitly disable hover
        ),
    ),
)

# Stroke Width -----

_ui_stroke_width = ui.card(
    ui.card_header("Stroke Width Only"),
    ui.p("Increases stroke width to 3 on hover."),
    ui.div(
        input_map(
            "stroke_width",
            DEMO_OUTLINE,
            mode="multiple",
            aes=aes.ByState(hover=aes.Shape(stroke_width=3)),
        ),
    ),
)


# Stroke and Fill ---------

_ui_stroke_and_fill = ui.card(
    ui.card_header("Stroke and Fill Combined"),
    ui.p("Changes both stroke width and fill color on hover."),
    input_map(
        "stroke_and_fill",
        DEMO_OUTLINE,
        mode="multiple",
        aes=aes.ByState(hover=aes.Shape(stroke_width=2, fill_color="lightblue")),
    ),
)

# Subtle Highlight ---------

_ui_subtle = ui.card(
    ui.card_header("Subtle Highlight"),
    ui.p("Minimal visual feedback with thin colored border."),
    ui.div(
        input_map(
            "subtle",
            DEMO_OUTLINE,
            mode="multiple",
            aes=aes.ByState(hover=aes.Shape(stroke_color="cornflowerblue", stroke_width=1)),
        ),
    ),
)

# Stroke Color ---------------

_ui_stroke_color = ui.card(
    ui.card_header("Stroke Color Change"),
    ui.p("Changes stroke color to red on hover."),
    input_map(
        "stroke_color",
        DEMO_OUTLINE,
        tooltips=TOOLTIPS,
        mode="multiple",
        aes=aes.ByState(hover=aes.Shape(stroke_color="crimson", stroke_width=2)),
    ),
)

# Fill Color

_ui_fill_color = ui.card(
    ui.card_header("Fill Color Change"),
    ui.p("Changes fill color to yellow on hover."),
    input_map(
        "fill_color",
        DEMO_OUTLINE,
        mode="multiple",
        aes=aes.ByState(hover=aes.Shape(fill_color="khaki")),
    ),
)

# Combined

_ui_combined = ui.card(
    ui.card_header("Combined Effects"),
    ui.p("Combines multiple effects: thicker stroke, and color change."),
    input_map(
        "combined",
        DEMO_OUTLINE,
        mode="multiple",
        aes=aes.ByState(
            hover=aes.Shape(
                stroke_width=3,
                fill_color="khaki",
                stroke_color="royalblue",
            )
        ),
    ),
)

ui_hover = ui.page_fixed(
    ui.h2("Hover Highlight Demo"),
    ui.p(
        "This demo showcases different hover configurations using aes.ByState. "
        "Hover over the shapes to see the visual feedback. "
        "Note: Opacity changes don't work because hover creates an overlay copy."
    ),
    ui.layout_column_wrap(
        _ui_default,
        _ui_no_hover,
        _ui_stroke_width,
        _ui_stroke_and_fill,
        _ui_subtle,
        _ui_stroke_color,
        _ui_fill_color,
        _ui_combined,
        width=1/2,
    ),
)

# Put them together ------
def server_hover(input, output, session):
    pass

app = App(ui_hover, server_hover)
