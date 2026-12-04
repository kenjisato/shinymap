# Gallery

Small shinymap apps to copy: each is one directory with app.py and requirements.txt.

shinymap works with any shapes, not only maps: seats, a color wheel, a floor plan, a flowchart. Each app below is one directory with `app.py` and `requirements.txt`. Copy it, run `pip install -r requirements.txt` and `shiny run app.py`, or try it in your browser. The last apps use the sample maps that come with shinymap.

## Seat picker

Click seats to choose up to four. Each seat is a region drawn from a plain SVG path; no map is involved. input.seats() is the list of chosen seat IDs, like a checkbox group.

![Seat picker](images/generated/gallery-seat-picker.svg)

[Try it in your browser](https://shinylive.io/py/editor/#code=NobwRAdghgtgpmAXAAjFADugdOgnmAGlQGMB7CAFzkqVQB0wGGBlOKC5dAS2IGs4ATimIAbHr2QBnNhUnIKpZMQAWpUtOQBXdPMUAzUpoFY6EUwFEoKqTORc5UZALgBzLuWQATAVADuEZD0BUhhkR3QRKC4A5gA1AHFOdmUAbmQIRRgMOzlogDdSETy4TxMIaPRNCixpdkkACgBKHPllOGQxSQ5SPSVVaQDajgBJABFJIjF+ML64PgAjUgAPZBdg7TLTACVNCBRJZWjcJ12wzBxcUyZGRjMIIJCpQ4hjrhh0UgEOAEFMImcIJ5BERNFwrvdgqEDkcsjo3h8vsgAPJVMQQOBECpVAD6sNMDyhz1wsKwMFIQLs70+HAAspoRBQuBE4OCAMTIABihgETlIvjkPWQcC4LmUHCGkhQDG+AEYGMgsIrkAxRgAOBhENjWRwygAMyBWeqkAEdNFBnKYJcgALzI1HROBYAnYzw8Cj1UzIL3IECe73+vQMEDBXwAXxAEFDDBQgbANJAMoATMgAFTpUM+pOpuwZgASCeTaYCAGpkHqM7EC9muMhS+XkPms0WMwAtJgBf3egw8rj-Pl2ALUTTwHxUD1gb4AIQAwqMGI0-Z3Ap90gOnFAIC44PUZUQAJwLjteqMQQ+mDDobGgm1aLg4KBb7F6LhLEoeo+3rDKADM4+nqnUdptF0ZcjBsOp5wIRcB0qChcQwccJQ1cDZCIMkgWtOkGSZERtyyJZsWkXDiEZchrQAFkaIg2hFMVrQYRNyN1dAlkg6DQSwQwKFg7EqCWd0GBUQCzDAKjTDPO4gV6aQBGKAR6ixCgiC42CiGkSRJHcU9EGggABAEgWMPiKGgqS+mEpodI-f1nAoIwAhYOBiKoTwpTAWtkHHIgGCwAArUhonqSRqTfRSahkBpGii5AVwYDJ0XncFz0wG9fnQeoLyvXsbFkwRD0IVAKFwdAEBQMBjLAUMiHAaB4FoMBnFNLhnHgShJCwCh+IKsAyEoagKHq6EXjxCBuqKkr6oq0MAF0gA) · [Source](https://github.com/kenjisato/shinymap/tree/dev/packages/shinymap/python/examples/gallery/seat-picker)

``` python
"""Seat picker: click seats to choose up to four.

Each seat is a region drawn from a plain SVG path; no map is involved.
input.seats() is the list of chosen seat IDs, like a checkbox group.

Run: shiny run app.py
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
```

## Color wheel

Click a circle to pick one color. Twelve circles in a ring, one for each 30 degrees of hue at full saturation. Choosing a circle never changes its color: the chosen one only grows by an outline in its own color. With mode=“single” the wheel works like radio buttons: input.color() is the chosen circle’s ID, or None before the first click.

![Color wheel](images/generated/gallery-color-wheel.svg)

[Try it in your browser](https://shinylive.io/py/editor/#code=NobwRAdghgtgpmAXAAjFADugdOgnmAGlQGMB7CAFzkqVQB0wGGBhUgG1ICdkB3ACzhw2KYmwCWxANbIoyYmM6i4yCqWToJ08srIdOWOhEMAVHkIBuOhUoDOyMRBnJODgOZFtyAGZdkcKMR8yADMAAzIACZwrpyCdqReyHwArspQFN7JbGzINunJnOli5AYQzHykpDZuTvKKbMoQcJbcgVAQrnB2YhR2ulwoFAJyFTbUyJ7kbLjIMaQ8dgBGM+2GpMkU4k32jj3xPI79+sgA6j1BMKRRALwM1R0NDCrD-II5PFySduKSyoURxUMiw2qggNhQDnQGywRwAFABKex2IY6UbjOpKADkdgAkgARDzcABynkWcB8sWeyi8ChsFEMok0pUMACVkhAUDY+A4Zpx2TJMDhcIYmIxGEYIGIYOguBkYOk+CKIF5OKQYLluRAZlKZZwMgBBTBEWIQKKcIjJMRKlVqjU8+XoezS2XIADyGy2cCIUC6REhGwA+g7DDb1Vz7RgsDZzK4nbqMsxrI8JQBiJI2NiwsLIABU9iIAEZQqEAKREACspcRFPsyGuyHCWCbyALBcMzFdABlXSyAMp15AgQzIEfIBixCIMFAMFNeLzF4sMAjD0cMLjtTpTsdgWdeAAcC6XK5HDFwQg4PC3M7nc8XhGP27aetiyTGV53B9voSPjlXYBighGLQM7Fl+P6jtuNjoC4HQALQAdQ74pqB+7fvev4nmAxC4KswE7ihc7gX+UAAF4FHASHFp+XhEZhixsKklELoR6EQQw5jFA09J4SmB4obR27yp0lBQEhX4scuGHbqqb48V+B4-gAvkqhhRIkESkBQsJiBClBEByOwZPWBYAEzGm4KBeBw6QDpWxqWdZRktgWiKwQAfMgib1HAiAPqKLBJsoYgTIkjjkE4MGxlAqrshEyCwqERChPCRB0tFFA1DZKIqKQ2D+eKEGyPWJm5sg8pDDgwV5sFAD0yCOLBZUKpVyB1SZD6xBQBSOF5SiwsQAAe1wxaasKRaV5V8DCVSwlAKXICZ83YcN6yjeNeaTVGDizfNi3GsN8IqRAabGMMHFwDwABCpADcgDRQJYdiqraNbZesmwOMoQw2fKvx2LIgRVOigWzKql4QK8QgDu6H1NLCHXRMUYLXCA0DwCgwAaVpYjwgAut4vhiPpsBBY41DJPAhRULCHbdn28KKZJEHwBQUAROkUAo+xYgXddA3vrBABsgvIELIsFsEJUS+1YCM4Yh2psgJITB6n0yKa9VqBULR+HOcDEBQqVqBAmmarGwIZNlKR-P4gRdFSfhngA3FShhpoDYyHCDnS9E4QyaCrsOk-YvvzIc7BcIYkNsAGPp2PWcdYJduAAOIxeg8NSTmOZDlJEFoz5MhdEnuC9qz1MPhBEGLFAYzXInvZ8BgcCwjS2QBkc1wCANAapRQqq-AGPBiBEQzXMlTNV1P2twJw1wkk0k9TxBYwNAb9fF43zet2I7ed93ve5P3pCD-vcA933A9wEPI9j4LKWV6OCvLwT3AF0QB87J5XY9r2WA9HAGANgEQPmUhABWhgMDoADJaAclocBQE6AGGkA04AREzhBeBfBgjwzAAABQDgDCOnAGAPykv6CgQYMC4KOEuXgAghBEEuDcO4bhHiECLjYa40dY6+iSHAMQrg+AUFuGASWoR0D8zAGQzBYgsDvShJQy0NC0RATIRAiUalcizxaNpCAiiPAbAMdomw1RyDwl8lJAAAiaM0WBLQPi0R7agCJLEvwLgOCh009AgLzqOMQoUSZIiVtoNxL9RydW6sgeBGcWCqJQCbJopDH4jhsDwdIgQ4FyIBOYWEdJcANGuDRMAw9R58EQILQBTsBCCOERUqpNcpBzFiogEAtNf7AALrjRSTt5ScFcA4WCixNKqBgIgUIWByyAOSX4kckTOCOHgTkvJ6SKCBAtHIjOxTyhAwMqjEmil4ptJ-n2TpJNumHWkRoyBmAByGgzlAmBRNtGcBaArDhYAKC4HQAgFAnzz4UFlkQcABdaBgFiAAR0tLEeAlAbBYAoANQFRAsLkCoDQP54YtTBggB8r5PywVUCRbLXGQA) · [Source](https://github.com/kenjisato/shinymap/tree/dev/packages/shinymap/python/examples/gallery/color-wheel)

``` python
"""Color wheel: click a circle to pick one color.

Twelve circles in a ring, one for each 30 degrees of hue at full saturation.
Choosing a circle never changes its color: the chosen one only grows by an
outline in its own color. With mode="single" the wheel works like radio
buttons: input.color() is the chosen circle's ID, or None before the first
click.

Run: shiny run app.py
"""

import math

from shiny import App, render, ui

from shinymap import Outline, aes, input_map
from shinymap.svg import Circle

# hsl(30 * i, 100%, 50%) for i = 0 ... 11
COLORS = {
    "red": "#ff0000",
    "orange": "#ff8000",
    "yellow": "#ffff00",
    "chartreuse": "#80ff00",
    "green": "#00ff00",
    "spring-green": "#00ff80",
    "cyan": "#00ffff",
    "azure": "#0080ff",
    "blue": "#0000ff",
    "violet": "#8000ff",
    "magenta": "#ff00ff",
    "rose": "#ff0080",
}


def dot(i: int, n: int = 12, ring: float = 50, r: float = 11) -> Circle:
    """Circle i of n on a ring around (0, 0), starting at the top."""
    a = 2 * math.pi * i / n - math.pi / 2
    return Circle(cx=round(ring * math.cos(a), 2), cy=round(ring * math.sin(a), 2), r=r)


# The viewBox leaves room for the outline that makes a chosen circle grow
wheel = Outline(
    regions={name: [dot(i)] for i, name in enumerate(COLORS)},
    metadata={"viewBox": "-66 -66 132 132"},
)

# No outline and no hover effect, so nothing but the hue reaches the eye; the
# chosen circle gets a thick outline in its own color
wheel_aes = aes.ByGroup(
    **{
        name: aes.ByState(
            base=aes.Shape(fill_color=hex_, stroke_width=0),
            hover=None,
            select=aes.Shape(fill_color=hex_, stroke_color=hex_, stroke_width=6),
        )
        for name, hex_ in COLORS.items()
    }
)

app_ui = ui.page_fixed(
    ui.h3("Pick a color"),
    input_map("color", wheel, mode="single", aes=wheel_aes, height="320px"),
    ui.output_ui("chosen"),
)


def server(input, output, session):
    @render.ui
    def chosen():
        name = input.color()
        if name is None:
            return ui.p("Chosen: none")
        swatch = ui.div(style=f"width:6em;height:6em;background:{COLORS[name]};margin-bottom:0.5em")
        return ui.div(swatch, ui.p(f"Chosen: {name} ({COLORS[name]})"))


app = App(app_ui, server)
```

## Floor plan

Click a room to step it through free, in use and cleaning. Rooms are rectangles drawn as SVG paths; their names are text in the annotation layer, drawn on top and not clickable. Cycle(n=3) moves a room to its next state on each click, and input.rooms() maps every room to its state number.

![Floor plan](images/generated/gallery-floor-plan.svg)

[Try it in your browser](https://shinylive.io/py/editor/#code=NobwRAdghgtgpmAXAAjFADugdOgnmAGlQGMB7CAFzkqVQB0wGGAxAG1NICdl1WoIUxVgEtiAa2RRknDjGQVSyAM5V0yYRXkALGQFcA5luQAzTnDhFhEZLqVxJEACbIhcflf1Y6EbwCVZSpJm0nDEFPz6rHCBjpxQAO7WUIEAygBqAOI8UBRaSgDc2nDC3NDwgVDBVAAemlZFDhCk4RTC5N58uHCcRLEJ1uTypGr8zk2aQqJiUABGUVjIAMK4rgAUEAC8AMwAlMgwpABu0ZLSskPqFIEQcLXKLXDeg27ERpPiRKPqEOi6FFgyUgwJSrPYwDCBODHTi4M5Ai4aQIqHL2CC6GAzbpeHwQXy6ATKLRWWGcfGSTA4XDeJiMRg40zwpREiCw4QwdBcTQAQUwRDMTm6RF0wmpEAZciZxPBajZHM4mgA8n8RDdPtFLD8-gB9aXecWEqUYLAHRz2WWcpYrKKigDEyH88IAkgARZAAWgAfMh1rALMhqkRcER4sJHLkiFpioYKDs-AqFQBZFLIDbIEDeZCZ5AMdgzGZU2irBgAGVIeYLRAADFWiABGABM1eQAE5KzsCBmswxSMZjKI4FqoAwUEWwAre-3kFyGHXGzWW03W+3O5nuxPiAOZsPvQxx32N8gAEIz5D12tNxeX5fWLtgMQaV7UbejgDSD8jPkIyEvRFbdfP15ZtmYDwHArQQPoz4MAm5jgZBX5-gus5NrWAEdjeq5gCoXBQPojyFgwKQKHEeEnmeP5IcgqFtuhAC+3gpAAKlyjEAKLJqmwAMKY5gngw9S2PhRAMK47gQQwAC6DHMWxWqLAqxYKr4HHIFxYA2o4xDGBuADsfHqdpUAAKzGfpNrGKaABsAAcQ5gBJmZ2uQ9h9qwrA8N09woqKvD8CmyBKhQKpwFg4pao4ogUEWGFpiuQHIAAVAlICcKGKDGNBIDVLRaa4DlAASWXIAA1Mg8Q5WkICwqVWgFVlOUAFoMCYXDSKGRCrFqRABsgQZlRGez1L48ZJlgGhwMCoK0eh8W3lqfCYqwSjblxMWzZm6ZretQEMBQuDoPhKC7bcFAznF207WA1TbtUJVlcgAD0p4zRds0MAWKDVcgRhPfWL2vZdNSnbQZQWOdAPHbUg4QK8XDbgwMCho41qEODr0MI4QJWPwFBajMyRwMF8MgUjKP-QDmHGOQuNKMIABeh1UQALOTFPcdTWrGLAwisB9wFKPwShunYqUZajW2zfREvxVTpS+t1gbBhG3z2iNKRYIcUCsLo0SgmjyASazc3wOEjg5HZKDpmAhzCHA8SHqQ120Awbr1u6btbJWTOnl7+n6Ho6DLbQVuAsC24iCoqzDYmKQ7LR01xVLOzGkcA6dN0o78OMORtJ+wlgPNsyE0HsY4naCo3CYPPuQd3DIlQLXcLk9ih4E5C80QSiKM3yALcXyBiOYajNyUyCkIkLikOwnDeCa9ipssaybFEECrExLHse2kjRBsUDRFgh64BkAerK3u-746ArVHAjirK5rBamQ08bOvsnyYpyk7F-HRF0tg4nKmPeSgD5HxPoXRaShz7AMYidO+1dH5Ty4BsBgNpaxwHrM2LYW4vwqBkIPBBz8AByzlv44gwOgLUwp-LChwLhAcfZr63zijQrQWxRyLBEOIU4ocLivAiGaK4XkqAMEAlmKwvxcbSlHK3E8vkIBEDnhsOeapIF9z-kAiMUYtAUGQWALYjZ0BO1EZmGhpA-gSMocIUc9dbAiPQqXUUppjDKG6NCVY4i-hEDMRQCRndoi03IDsRAcUAAC-JTScCwMKOKTihG2FBME6W9cAHfAkQCAIoIx7cBAFLbaMh4iBE4vrICNDwj6GARQTgqxSm4QqbfUGW8anlKwBQW+r92LAGScAvCUVUqOCrDsCSpCKayzav070oMiAJS1INaw0dRrjUmqXbaUlpZmAoLoTg1gmkVNmFEaKFMdktMjFAW+RzKnVOEC02pxzRwOhgHYmwVyykVK0KOIi3kwBf2MRdc5MxSCOFwKsBK+SlA-O2kIZISgtS6PCHMewcKojCzkPEN0UA-ikDOtLBxZDMD+R5OgVY5DLF+M4NCUuX4wB7QOrQKlJ0wDTTTJAX0tKzAAEdhRmHgJQCptRKVkEoNQCgtLJQsl1BASl1KEAoDpXy2iEkgA) · [Source](https://github.com/kenjisato/shinymap/tree/dev/packages/shinymap/python/examples/gallery/floor-plan)

``` python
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
        **{rid: f"M{x} {y} H{x + w} V{y + h} H{x} Z" for rid, (_, x, y, w, h) in ROOMS.items()},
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
```

## Flowchart

A process that shows where you are, and explains each step. The boxes are an output_map: the server colors them with @render_map, steps done in green, the current step in blue, steps ahead in gray. Back and Next move the current step. Display(clickable=True) also makes the boxes clickable: input.chart_click() is the ID of the box clicked.

![Flowchart](images/generated/gallery-flowchart.svg)

[Try it in your browser](https://shinylive.io/py/editor/#code=NobwRAdghgtgpmAXAAjFADugdOgnmAGlQGMB7CAFzkqVQB0wGGAxAG1IHdiALKAJwoooydH1LE4AZ0nIKvCskndOMjtzh84yXKQCuyfnCJQIAE2RwAHulZQAlhBlwoPRVWx0IngCrrkAI1JLKQNNAwhkPQp0XQoAfRgMFDktSQ0ANw1kMnY+GRSYZA47OWQAAU0zDQSMIkl3GVNyOE8HZABzTWoiFOzdPkqFerh0ZDb-Vl0jNxGZKHUoczbOqFwsZAAhFwBrcPMAOSsFGFJM2XVPYn7BmexkABE7SRtVgApiVjtibagJuABebx8KYASgMrEkpGQiW2IV6gWCMg+Xx+f0QrQgMQoWB4-HiyO+rzBT3OWgAkvdIgAzUkBILZT7fOCmLCeTwAJV0EBQSgcuGQwIiGGweDZjHFbIgVLEhV5EH5dhg6FIAmQAEFMERNC4KHZMlrqKYNERdHZJdLSLLuHzEqNFcrVQBZWrIADysU+EGmUCkRCiWJq6ANVT4gc8FqtNowWBORrGSpVCkez1suElAGJkABldzICnIAC0AD5kK9bP44KwiEbJMQ+HZ0LryCDPFnvABRAAKWeQ-2QIE8yCHyAYOVYcGIFAYKFeDAAwqRWOPJwwiAwAOJQFJ8Wl8KAcZCmLdQFBUuzjyTGRT9TK4YwRNWdsmssAggiD4ej8cmael+ffrxCBHMBmDsSxZFwdBfUPMRRlMXQbC+LdoKNYg7DjNQt1kKEmiKEpuA6DBJBfN8PyHBgrBsFUWloWcwHbaxchotcwE7dgFBMcxJF0GBEnrAAvLQKChNItEwhReiPChhGIExwkkDgNBI98Ik-MBY0rX86MdUgjVYVdgNAjjoV0ytziwkwFI0fI-AARymeo7HIZSyOAzQHSnWiGHZEZEwMhgAHV6yoZAENpSzFJ3YpSl6M92n6OF5GvTBEzGbEGFIiAAF9PApHs+0+epXjbLssxbCAAqIAAJIh10fXtkAADgABiIAAWVrkAAZmaodMwRRQ7EEvZaWeFwtCpFVwlCMQDwrChFOoOlEU8R18z7KrkAAemQAAmSVPCNGkETiSxXjsFAHAoMFizGSh0VUodNAofoIjsZAACpSwC5AAGpkDqztyslXFVT7WdHrdD0HDgLAIziUwvgoCHh1R-tXLR4cPo+kB61MU8GEdEATrOuwQSy5Beu4EAAop9IQCqinqYLWnkAALQYZBJp3OwtXQu6LAgHiNGQ148vJlTMcxzM1QGFQAjgBa4CWhEpCERReCpBQyxhsFOIMZAFnMV4KHrEx2nHcqpbRhg4iUKAtckX9gAx63hwHMAKEgmiUAYT1mOAywAEZfxJ86boB+r-raljcBD2g1vuFjLH22gw7Jwsmtj1OUETnLIbd4dubGAW9wgdo4FeIOiHHCAxfuMqrcL5AAF1Jeb22jad2gXYL5uPa9qDfwYZVWFwdpyH8sBlSu7uUGAcCC2QABOIhE8zmPkEX5Bq+QROiG31e9-zaOW-z5u0eL8C2ledOwWL962jLiuq5r6h68bpvC7b13Mdt8tKxz2QL3C+qMBx91AcBQePsoFHFXL-UBDBLChyCKdcOf1kA-R2rtdukDUYMDTAnCkuC8HkU9nA2gACqwIIvgwKglh4gmB4CqYe6l0KmHHPAiBiCwBNBgA4Ew8R-BQDSP7Vh-DTAcOYjQjuYBJqUDtkNGBQccEyMLgweR8QqSwHPIQ32YBJCWQLGkesVIuGkPPngh+RAyy-ErEQOIxIIjUGFnuKgxUOzdiwOkKAkwpBEi-m7H+3D8FgASIrRYx5fwe3SHYOAHANhBF-GYsABZdqFnScTVBZ1a4fxBBHQGGC2oUwZkUnKYAsokNRpYocgSYynDgHEVMGg6INL4KmKedtNYUG7ixOIXcMquXqZkJpqwWkMBMBAUg0kmyAT6VQ7u5VgYQFBowkIfYfTEQ2LgdcYgEIo2HF0h2PT-ibKwAAGRhq8eoYhYRxByCqf4DB0wADY2oAHY2qNX8AZG5pA7nFFMHIf4QcsAAFZMqo36c4UwkhTlSCwFmXgUFXhniXPcxcjznlvM+d835pt-mNIeXwJ5YBXkfK+T818JDRkVghPC4i3gjiovPKwDFuRSXpmalSIO7zdpQHxbcolmKSX7GaJlZZh04A0mGOgdlKpJDvGuNQQQd1rqFhLIjScwAbl1FNi3B6oSmAgVZSILIsqUBNC9B0LoEAiBXAGCqgIfjjBGxtasF8xrXLPVeujbheN9Hpn8P4Kk7zTDNU5nYGk70AA8fRHWUAsBCLQzzl5dWIGCqkphI3Rt7H2B1NxAEprJXAXacBGpUgjYwbh1iBT8zaC4+AbjK7i1cvnSUwo4imgaqaHAUAK5xDPMEUwByhy9u4F1Oi9xjzhF8bgSQTw9UjACPyWVGUSH+liIGOiqyDKrKIBpf4yYXi4HeIyVE45ATAjgG+AwUh-irLiJsog6g7DtG4BQUlQcXnNXQMg6lrle0OADDqJyEA4j+FiMJOuDBhHfCnlseDAHIZAcxFu0D5AINQfIHRL0DCp6HHw8h1GvbN3xHocjBga6gIOH9le0EJDSOxADKaOivwojrs8JKqoMqMgtOA7EP0zHBOKCkAu5shrhwFqdX2bUk49Swx8X414zVlmowqM4eTmQsDSqpBOKckMNOge03ATIlBzpoexHB7YgSjrIDiESSTmNpOUCwGkZGiQzoueRhHXeqm1PDiM1p2Gun9OuSC7qEzZnkYCexHh66rk7MOZBE5tG3m3OK1ePwuu3miQYN3rk8Wmcg75MlOpyoRpQy2kS9K7IvABCOYQT6vgERnToBZei4l-xZXyryEqhNPnSteEMxVpSFGasyvcI1-1itfUpJzMukAuWwT-SDhTUgNIQCFYbuTFAIASrdmAHlYAy2W4t2AM1M+TBhuo0zLFnE9X8Tnry7wGQUzkBKamKFSg55aRnjyAoAk2w6hQlhMu3oth6iRC9K5IHzIGpyci4p3xUxXhiq9AFocEWFM6apHplcI3NNI509FizWIHt4nuee2ztXkupdRnDlk7myexApwIKnKIAllcC6NvgWBTQTYMIEWI03rZRoZCiZkeWpkKDaAdrM9OpbNYiL29r-4UQG1ldhAUMKhdRDSiRBBVDqxSDrA2WZDV5cnfPVLkELcmuzZa6FOwOBXi9r+eXWxdLb2sJN7WesjYwPceFA1DU7XO2mjqHxvg5UgKe29rQchDCKlEHANAeAifND2TsJoeAlBiIUGT0QMAZBKAqsT3KXA1WIBx+gYnijFSW5AA) · [Source](https://github.com/kenjisato/shinymap/tree/dev/packages/shinymap/python/examples/gallery/flowchart)

``` python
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
    _shafts=aes.Line(stroke_color="#64748b", stroke_width=1.5),
    _heads=aes.Shape(fill_color="#64748b", stroke_color="#64748b"),
    _labels=aes.Text(fill_color="#0f172a", stroke_color=None),
)


def step_colors(current: int) -> dict[str, str]:
    """Fill per step: done green, current blue, ahead gray."""
    return {
        rid: "#bbf7d0" if i < current else "#93c5fd" if i == current else "#e2e8f0"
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
```

## Park finder

Click states on a map to filter a table of national parks. The map is the US states sample map that comes with shinymap; its region IDs are two-letter postal codes, so data keyed by state joins to it directly. input.states() is the list of clicked states; with none clicked, the table lists every park. Parks are a selection of the US national parks, from the National Park Service list (https://www.nps.gov/aboutus/national-park-system.htm).

![Park finder](images/generated/gallery-park-finder.svg)

[Try it in your browser](https://shinylive.io/py/editor/#code=NobwRAdghgtgpmAXAAjFADugdOgnmAGlQGMB7CAFzkqVQB0wGGAFKAJwGtkAzASwgAmcNimIAbXsS4BnClCrTk5ZFGQwMyCqR68xVNis1QARmLhLuyaBV7koY5OnYdpWOhHcAVABbn16ZF5FCl9kAFUAZWRZeThFaVh0MzUNEPlkMnhFAHdeEOjvflx-AG5AikU2OABzWwhkAEkAEUV2OHcKbNIAWjMKfUdSGIcyIWkiaW0BeVUOOFw4AWRjXGi5KmQAK1J+YO085AFeKuIKMVw3CH50AFcKLBiFAAoASkDg0IlZCwyJKUW1rFpGVcvkIORzOJJHMBEQQuY5KZzF8Ku44AA3YSrJycLDIVicVpVQzSOBmU51H7w8JRax1eyOZzjHhsUgwTShABy8npDgJHHcEWE6MkyKCFGQT28-XQ0kQAHp5dllVgILKsNVSOj5SZSHcbtJ5XS7GJujiON1pLhZHAYFhpTAXpd3AAlG4QFDSQoQVZsd0qTA4XDuJiMRgeCDcVnsr1FQIwdCkNgSgCCmCIVUEwiIN14Icj0YKRX88cTycCaruAH1-O4o2yiz7-Fg9Wd+OZeAmkxKxKQoAIqwkE2Z8484sgALzIXv9weJMxPBgGwfrOIMF6CzwpzwAUSrnJTAFkd1Ep2PXPA5NM5MAGNAsgwALq3sDUJ-IZAAYmQDAA6gBNBhkG6AA+H8wF-XA2X4aomAjb9+WAsDqXPcpp14cd+HcZgUxdABpU9kBAdwPw-BgU2IfteCgBgUEXMBjwYAgXgIEjSPIthiF8aRaMlBgwk8JiWLYsiwAAIV4apkDE6gBF4+jPAADSE1j6nY8S2FwYhzAAYSgH1yHk-jBMIYS1NEvSDIgMR9IEHjaHogSVJE8CdJuXAoG8UhqlUAA1ewzGDByGAAeQACWc8zwKaOB5G8ZB-LEQKjLAHSUyY8DOV89dVNI6LqHsPNgrAFM8MivKGB3TE2GqGyxhSgAxAAZcr1IAcRs4gMLYFLDxM5jcvathbOQSyoI8YqUwALVa0S2uGwRkE8OAtAmui-0A0zBrmqp0giGBSA4VZDz1SgoF2FLOR0jKGE8TkcpchgwqgbJzroG4AAYACZjGMXgEtIMRKPBNdirChpZvAgApIZvBuVRPCqdpirSyGGEPWADvyPTMRSvDNoGx6GNOiUXXOq5hBS390q2onOTgbJkBdXhquQNqk2qZH1og7Laai0LzgTSQqZpwn+bAF1SCkY6SfJlKdJCtGwCFABHG4dholHRbMirld8aBBD7bwUt87XtvA-8yV7bJZAhKmCfAvqbrAZoHvF-8hltPIub41KzaJqa6hSpy+YAX3zDB0CrXNJ2QXMcCgTmqz4AAPRZFyi+PvAAZnonS-hkVc9h0Rb4WOKweRNRlCTdvLrmrfx6PPDLzyIA6hAnBgYBuPReCSZGiF8STpU7sBs4ANg+9AU9r0j49bW4KCrKgU4oJuvNyCBYLAHW594Fs7kX6PeHo817LMjcI3cIRLFJNhqqeeuKCIBe7gmOJpDqF5EBcgABTMhBsCwCvCgLkb4FFIJvaorwf5RTyugaEAIzzdnTk-B4RdXhKAMMAR8l88p5SqBQG4bB6gMAiBvGCKAgIAGpfZEAYFgbY-AngRC3LufcR4TzAGkI+HgSZogVkcIggQbx+EMACoCBQ658x5X-rJYQWBcxgLgJYM+MCXLwOEbHUka80HnkwfwnBeD8Efm-CmauMgN45H1ioH0Pw8jxCLu8IR-xYRYJUGIV61pAiWHBBADsPE4GkVZDbWOt4gkmPjnIaorgKBsCeFExOsSBBPHNCxOO+9onJPovQsAjCdgQCeNkXwVQXhlI0SYvhBhzREGKcIDs9QcL4QiFgb2MBpCvAqSY3gvjSASgQa49xAyYTIAAGTRBWkUkpcBjEmMfF05AhDiH1ESTE4BJgFwLLyqs2Jvh+wJMyUk4B8SdnAO8PRfkOUMnrLWSEeiEQi7rjKebSp1ysnAOMKQAQuAngACoQnSF3q8j84goDSGkFWUeiJkjQrgJadk2RuhQDuKQJiCzL4R0wLHNM6AniR2Pu-e+whL6EFQBQXA6AEAoDACAsAociDgHvFS1AVQ1bHFtNQCowDV6krAGQSgnLaBgFjE2DA7heXkspUK2lodHxAA) · [Source](https://github.com/kenjisato/shinymap/tree/dev/packages/shinymap/python/examples/gallery/park-finder)

``` python
"""Park finder: click states on a map to filter a table of national parks.

The map is the US states sample map that comes with shinymap; its region IDs are
two-letter postal codes, so data keyed by state joins to it directly.
input.states() is the list of clicked states; with none clicked, the table lists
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
```

## Prefecture population

A map of Japan colored by population. The map is the Japan sample map that comes with shinymap; its region IDs are the two-digit prefecture codes “01” to “47”, so data keyed by code joins to it directly. scale_continuous turns the numbers into colors, darker for more people, on a log scale. Display(clickable=True) makes the prefectures clickable: input.pop_map_click() is the code of the one clicked. Population: 2020 Census of Japan, basic complete tabulation, Statistics Bureau of Japan (https://www.stat.go.jp/data/kokusei/2020/kekka/final.html); the prefecture table is reprinted at https://www.mhlw.go.jp/toukei/saikin/hw/eisei/20/dl/sanko2.pdf. Rounded to thousands.

![Prefecture population](images/generated/gallery-prefecture-population.svg)

[Try it in your browser](https://shinylive.io/py/editor/#code=NobwRAdghgtgpmAXAAjFADugdOgnmAGlQGMB7CAFzkqVQB0wGGAFAJzgDM5iKBXd5OlLpeAGygUAluRRRkMDMlIdkAKQxQIyMqNLsAJsgBGuQcLETpELHQi2AKgAs48xZIDOyCs7Uat72HRRFwV0L0cJbVJ4TwB3SW9kd0dJCFxQgG5kBM92AHMrZABJABFPKAFvOFsKWNIAWn1JAopBdi4efhcyfThPBgAGAEYGL1JkBgAWAHYGIndx-Qk5AGs4XDhDEyje5AArUlTPCnGE2yb2HlFcLCTiKGCAfTJKVN5SXmP+CGOfCF4YEY4KxPKkTlFdCCiEtWGtWMgOHp5HoXOg4MJggRbORkHJdHk7g84LcSh4glBcAAKYiiSTEFZQIzBAC89lYvDgAEpXGtfqj2tw+OxPDS6QymXBELZUiIKDhhI9Qs9afTKdyPOFuqRdspNUoIN0VWt9LdmOZxFIZMgAEwDW3IADC1HcnyUHFs6nQmiIRig7jpURgQTgVC8jIslogRAAyhRLO4pMRPAAhLpQXhu3xeuwQSmOCgUdDuRAAehLsQrWATEiweVIWD26BLSzjJZWpBWnzgkhLtttbbgKwZJY4qQeWHzMFEnKyVTanEFXTDEuluTg6FYYM2uNa+cLxbLFdiWBgjlEx7rDabJ14ax7AUkK1SJccsRL3fc3d7A2bohLAQgdtrRwfQOBsCAACUPggXpDHBbwPgA-R3HA2wIN4CAUGSVJTHZLQMGwPBbCYRhGBzSQgz0VoFG8YiIA4VhoiSFI0mySjWFaABBTAiHYKAeEkAA3OBeOoXpWCIXhJDohimOwtJQjYoQOOQABZDAiA+QteAoRUNOQdgYOBPT0FsWSYGYnDQiwKA+iwHQkQo5TWnce4nheKR-kQszGIs+T0gwE9tRcJyqOQUl3HJXAfLkliAuwLTaQNJSwt0KB9EeAIg2COi9j8ZBmWQNKMqy4NKQYPLswYTlbAAOU41SAFFo0eRraoK-Y-BPEN0uWYAGGgGIGAAXX6sBqBG5BkAAYgmMAhgAZlGeoAD45vsDtcFIJgIHqpqWtUTiOsqzRurjFsoDGwa+hGsa8smma5sW5a1qYXgADZpmmEZeEmOB+LoXgAE4Bg4fQdtsWa2AXToBB6FxVrMEQLSsIg+wGR1nU+WxmAAeWYABVAAZTj7CKXH2sKkBbCmqbBhGWgAFZHmta1mYGDmiEGa0GBQIYWYWgAOR4OYGLmwAGJbaH560hn50XxYGSZeZtR4FrtEXOZp2nBkZlWgfegZNbFuaBnelX5fe4WFdN2ZpceQWFoW43FcFlXrQdz6Xe1umJaBi3HiBp2XaegYA6DoGQ4YOWVemNXJnZzmnp52h3pZwXJm9rQdfmqW+czpXraT6PldoSPrQWuObejvXaA9215eL+bzftyXE7Fn2nrtvnHkW53q-mt3aGmL2B6Gf3aEFoYjYH213ZFyYi477Pfdl8Ppkj2eU5QZ33uD2e8+QOPGcmD3Z9LnuvpnrWV7mtmA8mIYC6b60W5QD3GemJfxetbvkGFx23875DxQMzSY7125Ylvgwa0E8e4LWtM-E2DB1b6wrlHMAC0GagMZv3JuCCVafUbsvWmc0nYB0FpQjBC0L6q0Fhzahtd4Gn2oW-I+tos6kJQX-IGjNr7IMwSA5A-MnaQLIXA5A70gZnybpMMOTNe4LUgZ3KY2D-5ywwafAOWCZECMmIffm0whaaNofzIYiDOE5wTgHAY0x+Hi3AQHRmVCB4zAfqPG+ABfKas0OAwAoFhJ8pkcxQwFLDLUuxEajlEKICEehZw+AciCZABphLwmIBECAeQRJJHGGQIMOkXBVAsuQYgxJIaOlIJCYwph8TT0zHOIQyNLBWg2isLayAIieDZl4CifRcSeAUKxNEGIXB+mQBtAsehJBQNmgsfUuIiqpH+vCVyRJkBwDSaYDcMMhQuCMDpRZXBYjIDqGILYRSfBZVROspkHJwJJM8IVNZ7lyCeXeJ8cqt8QDwxQDRRwWA6kDEpBAbkiJ0nBSIFoVIyA8aExJmTCmWAEhwBgO4NUniiC0gTJSE61gFCpEePkKw6LOQ1VBXRAijwpIdSkjgKA2THijgAB6bC+aQuljgFrlTAGaZpkZMyek0AAck8Dsjoez3BoztPIzkUDSFaVlCZHlTSTJzE6tmIgMBgrMgilFakRpGQsjZByOVnTux5HzMyKY9D0DMuqvK2mdLFU6WpZIHljItIOtsOSuivQVCflYGkykModKaR0rKeYfR-TkE5FKW+AABQy4k1W339UjZVcbO6kPYEKLQ6l0CUmiaIZ4VS9DMkeb62+s1Q1ylVUqUUqpuRdJSeMQSDwOTIAwlIWJc5RwglaI2lY8xxhrHXHqcQCZ9TVFvkO7chU+ICWElgdtogOSUlquQLkdFSFJv+ku4knAJWdz3fxKQy7NnUAoCGiAsp5ToBMsqMU5LSHpseGqeNpDSFzpNJ+a9tb72PqHWqKtu7k3AiwFJTu6bPU6Q-dm2m8MOo-rVAhqakgVBIY1Jug0n6v34dzd8LtkgcA8odEaRZ4rFyVHGJ+EKFAxXmhadYaqaGDIhiI3Swt7owAgD2s1VqtVgDw2Gt4ykfGGoCcOsJ4Kom43IBAHC4mpNyZCZE4gAgnjWM5lsARDq3FC1UqklGoNwJyWEFQBQXAaJaBgCoMyigYBMUKcgLABAKAwDsAAI5SXYPASgKEKAOYs2ADyV7bP+VCLYELVmbMefs45zxw0gA) · [Source](https://github.com/kenjisato/shinymap/tree/dev/packages/shinymap/python/examples/gallery/prefecture-population)

``` python
"""Prefecture population: a map of Japan colored by population.

The map is the Japan sample map that comes with shinymap; its region IDs are the
two-digit prefecture codes "01" to "47", so data keyed by code joins to it
directly. scale_continuous turns the numbers into colors, darker for more people,
on a log scale. Display(clickable=True) makes the prefectures clickable:
input.pop_map_click() is the code of the one clicked. Population: 2020 Census of
Japan, basic complete tabulation, Statistics Bureau of Japan
(https://www.stat.go.jp/data/kokusei/2020/kekka/final.html); the prefecture table
is reprinted at https://www.mhlw.go.jp/toukei/saikin/hw/eisei/20/dl/sanko2.pdf.
Rounded to thousands.

Run: shiny run app.py
"""

import math

from shiny import App, reactive, render, ui

from shinymap import Map, output_map, render_map
from shinymap.aes.color import scale_continuous
from shinymap.mode import Display
from shinymap.outline import load_sample

japan = load_sample("japan")
NAMES_EN = japan.metadata["names"]["en"]  # "13" -> "Tokyo"
NAMES_JA = japan.metadata["names"]["ja"]  # "13" -> "東京都"

# Prefecture code -> population, 2020 Census
POPULATION = {
    "01": 5_225_000, "02": 1_238_000, "03": 1_211_000, "04": 2_302_000,
    "05": 960_000, "06": 1_068_000, "07": 1_833_000, "08": 2_867_000,
    "09": 1_933_000, "10": 1_939_000, "11": 7_345_000, "12": 6_284_000,
    "13": 14_048_000, "14": 9_237_000, "15": 2_201_000, "16": 1_035_000,
    "17": 1_133_000, "18": 767_000, "19": 810_000, "20": 2_048_000,
    "21": 1_979_000, "22": 3_633_000, "23": 7_542_000, "24": 1_770_000,
    "25": 1_414_000, "26": 2_578_000, "27": 8_838_000, "28": 5_465_000,
    "29": 1_324_000, "30": 923_000, "31": 553_000, "32": 671_000,
    "33": 1_888_000, "34": 2_800_000, "35": 1_342_000, "36": 720_000,
    "37": 950_000, "38": 1_335_000, "39": 692_000, "40": 5_135_000,
    "41": 811_000, "42": 1_312_000, "43": 1_738_000, "44": 1_124_000,
    "45": 1_070_000, "46": 1_588_000, "47": 1_467_000,
}  # fmt: skip

# Prefecture code -> fill color; the colors never change, so compute them once.
# Color by log10 of the population: Tokyo has 25 times as many people as Tottori,
# so on a linear scale every prefecture but a few would be the same pale blue.
colors = scale_continuous(
    {code: math.log10(n) for code, n in POPULATION.items()}, list(japan.main_regions())
)

app_ui = ui.page_fixed(
    ui.h3("Population of Japan's prefectures, 2020"),
    output_map("pop_map", japan, mode=Display(clickable=True), height="480px"),
    ui.output_ui("about"),
)


def server(input, output, session):
    @render_map
    def pop_map():
        return Map(fill_color=colors)

    # input.pop_map_click() has no value until the first click, so keep the last one
    clicked = reactive.value(None)

    @reactive.effect
    @reactive.event(input.pop_map_click)
    def _():
        clicked.set(input.pop_map_click())

    @render.ui
    def about():
        code = clicked()
        if code is None:
            return ui.p("Click a prefecture to see its population.")
        return ui.p(f"{NAMES_EN[code]} ({NAMES_JA[code]}): {POPULATION[code]:,}")


app = App(app_ui, server)
```
