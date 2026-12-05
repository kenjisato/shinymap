"""Park finder: click states on a map to filter a table of national parks.

The map is the US states sample map that comes with shinymap; its region IDs are
two-letter postal codes, so data keyed by state joins to it directly.
input.states() is the tuple of clicked states; with none clicked, the table lists
every park. Parks are a selection of the US national parks, from the National Park
Service list (https://www.nps.gov/aboutus/national-park-system.htm).

Run: shiny run app.py
"""

from shiny import App, render, ui

from shinymap import input_map
from shinymap.outline import load_sample

states = load_sample("us_states")
STATE_NAMES = states.metadata["names"]["en"]  # "WY" -> "Wyoming"

# Park -> the states it lies in
PARKS = {
    "Acadia": ("ME",),
    "Arches": ("UT",),
    "Big Bend": ("TX",),
    "Bryce Canyon": ("UT",),
    "Canyonlands": ("UT",),
    "Cuyahoga Valley": ("OH",),
    "Death Valley": ("CA", "NV"),
    "Denali": ("AK",),
    "Everglades": ("FL",),
    "Glacier": ("MT",),
    "Grand Canyon": ("AZ",),
    "Grand Teton": ("WY",),
    "Great Smoky Mountains": ("NC", "TN"),
    "Hawaiʻi Volcanoes": ("HI",),
    "Joshua Tree": ("CA",),
    "Mammoth Cave": ("KY",),
    "Mount Rainier": ("WA",),
    "New River Gorge": ("WV",),
    "Olympic": ("WA",),
    "Rocky Mountain": ("CO",),
    "Sequoia": ("CA",),
    "Shenandoah": ("VA",),
    "Yellowstone": ("WY", "MT", "ID"),
    "Yosemite": ("CA",),
    "Zion": ("UT",),
}

app_ui = ui.page_fixed(
    ui.h3("Click states to find their national parks"),
    input_map("states", states, mode="multiple", height="360px"),
    ui.output_text("showing"),
    ui.output_ui("parks"),
)


def server(input, output, session):
    @render.text
    def showing():
        picked = sorted(input.states() or [])
        return "Showing: " + (", ".join(STATE_NAMES[s] for s in picked) or "all states")

    @render.ui
    def parks():
        picked = set(input.states() or [])
        # A park shows when any of its states is picked, or always if none is
        rows = [
            ui.tags.tr(ui.tags.td(park), ui.tags.td(", ".join(where)))
            for park, where in PARKS.items()
            if not picked or picked & set(where)
        ]
        return ui.tags.table(
            ui.tags.thead(ui.tags.tr(ui.tags.th("Park"), ui.tags.th("States"))),
            ui.tags.tbody(*rows),
            class_="table table-sm w-auto",
        )


app = App(app_ui, server)
