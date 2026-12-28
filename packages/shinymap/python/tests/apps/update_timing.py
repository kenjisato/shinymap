"""update_map() against React batching and @render.ui rebuilds (#155, review of #299)."""

from shiny import App, reactive, render, ui

from shinymap import Outline, input_map, update_map

AB = Outline.from_dict(
    {
        "a": "M 0 0 L 40 0 L 40 40 L 0 40 Z",
        "b": "M 50 0 L 90 0 L 90 40 L 50 40 Z",
        "_metadata": {"viewBox": "0 0 100 50"},
    }
)
CDE = Outline.from_dict(
    {
        "c": "M 0 0 L 25 0 L 25 25 L 0 25 Z",
        "d": "M 30 0 L 55 0 L 55 25 L 30 25 Z",
        "e": "M 60 0 L 85 0 L 85 25 L 60 25 Z",
        "_metadata": {"viewBox": "0 0 100 30"},
    }
)


def tips(outline):
    return {rid: rid.upper() for rid in outline.regions}


app_ui = ui.page_fluid(
    ui.input_action_button("both", "CDE and paint"),
    ui.input_action_button("back", "AB"),
    input_map("m", AB, mode="multiple", tooltips=tips(AB)),
    ui.output_text("values"),
    ui.input_action_button("rebuild", "Rebuild as CDE"),
    ui.input_action_button("paint_r", "Paint c"),
    ui.output_ui("r_ui"),
    ui.output_ui("s_ui"),
)


def server(input, output, session):
    # Two updates at once: the second (no value) must not drop the first's reset
    @reactive.effect
    @reactive.event(input.both)
    def _both():
        update_map("m", outline=CDE, tooltips=tips(CDE))
        update_map("m", fill_color={"c": "tomato"})

    @reactive.effect
    @reactive.event(input.back)
    def _back():
        update_map("m", outline=AB, tooltips=tips(AB))

    @render.text
    def values():
        return f"m={input.m()}"

    # One input rebuilds the map and switches its outline in the same cycle
    @render.ui
    def r_ui():
        input.rebuild()
        return input_map("r", AB, mode="single", tooltips=tips(AB))

    @reactive.effect
    @reactive.event(input.rebuild, ignore_init=True)
    def _rebuild():
        update_map("r", outline=CDE, tooltips=tips(CDE))

    @reactive.effect
    @reactive.event(input.paint_r)
    def _paint_r():
        update_map("r", fill_color={"c": "gold"})

    # An effect that runs before the map's @render.ui
    @reactive.effect
    def _startup():
        update_map("s", fill_color={"a": "plum"})

    @render.ui
    def s_ui():
        return input_map("s", AB, mode="single", tooltips=tips(AB))


app = App(app_ui, server)
