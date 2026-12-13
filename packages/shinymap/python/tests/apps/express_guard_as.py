"""Guard: `with output_map(...) as out:` binds the output_map, for StillLife(map=out)."""

import _express_probe
from shiny.express import ui  # noqa: F401  (makes this an Express app)

from shinymap import Map, Outline, aes, output_map, render_map
from shinymap.mode import Display

OUTLINE = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})
MODE = Display(aes=aes.Indexed(fill_color=["whitesmoke", "orange"]))

with output_map("result", OUTLINE, mode=MODE) as out:

    @render_map
    def result():
        return Map()


_express_probe.seen.append(out)
