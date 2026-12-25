"""Bookmarks by URL: the page key input must stay out of the URL and of the restore."""

from shiny import App, ui

from shinymap import Map, Outline, aes, input_map, output_map, render_map

OUTLINE = Outline.from_dict({"a": "M 0 0 L 40 0 L 40 40 L 0 40 Z"})


def app_ui(request):
    return ui.page_fluid(
        ui.input_text("note", None, "hello"),
        ui.input_bookmark_button(),
        output_map("result", OUTLINE, aes=aes.ByGroup(a=aes.Shape(fill_color="plum"))),
        # Its settings are never read back unless update_map() changes it (#155)
        input_map("pick", OUTLINE, mode="single"),
    )


def server(input, output, session):
    @render_map
    def result():
        return Map()

    @session.bookmark.on_bookmarked
    async def _(url: str):
        await session.bookmark.update_query_string(url)


app = App(app_ui, server, bookmark_store="url")
