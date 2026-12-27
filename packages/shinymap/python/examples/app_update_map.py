"""Repaint an input_map from the server: the user's choice stays.

Pick hues, then switch the tone: update_map(fill_color=) repaints every hue and the
picked ones stay picked. "Clear" sets the selection with update_map(value=).
A pick shows as a dark outline, so the picked hue keeps its color.
"""

from shiny import App, reactive, render, ui

from shinymap import Outline, Wash, aes, update_map

HUES = ["red", "orange", "yellow", "green", "blue", "purple"]

# Six squares in a row, one per hue
OUTLINE = Outline.from_dict(
    {
        hue: f"M {i * 50} 0 L {i * 50 + 40} 0 L {i * 50 + 40} 40 L {i * 50} 40 Z"
        for i, hue in enumerate(HUES)
    }
    | {"_metadata": {"viewBox": "-5 -5 300 50"}}
)

TONES = {
    "vivid": ["red", "orange", "gold", "green", "royalblue", "purple"],
    "light": ["pink", "peachpuff", "lightyellow", "palegreen", "lightskyblue", "plum"],
    "dark": ["darkred", "saddlebrown", "darkgoldenrod", "darkgreen", "navy", "indigo"],
}


def palette(tone: str) -> dict[str, str]:
    return dict(zip(HUES, TONES[tone], strict=True))


# The select look sets no fill: a picked square keeps its hue
wash = Wash(shape=aes.ByState(select=aes.Shape(stroke_color="black", stroke_width=4)))

app_ui = ui.page_fluid(
    ui.input_radio_buttons("tone", "Tone", list(TONES), inline=True),
    wash.input_map(
        "hues",
        OUTLINE,
        mode="multiple",
        tooltips={hue: hue for hue in HUES},
        # The first tone, so the map does not wait for the server to color it
        aes=aes.ByGroup(**{hue: aes.Shape(fill_color=c) for hue, c in palette("vivid").items()}),
        height="120px",
    ),
    ui.input_action_button("clear", "Clear"),
    ui.output_text("picked"),
)


def server(input, output, session):
    @reactive.effect
    def _repaint():
        update_map("hues", fill_color=palette(input.tone()))

    @reactive.effect
    @reactive.event(input.clear)
    def _clear():
        update_map("hues", value={})

    @render.text
    def picked():
        return "Picked: " + (", ".join(input.hues()) or "none")


app = App(app_ui, server)
