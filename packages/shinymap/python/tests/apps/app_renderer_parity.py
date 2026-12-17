"""The same map drawn by input_map, output_map and StillLife, for the parity test (#128).

Each scenario has an input_map ("in_<s>"), an output_map ("out_<s>") and, for no
hover and each hover target, the StillLife SVG of the output ("sl-<s>-<hovered or none>").
"""

from shiny import App, ui

from shinymap import (
    PARENT,
    Legend,
    Map,
    StillLife,
    Wash,
    aes,
    input_map,
    output_map,
    render_map,
)
from shinymap.mode import Count, Display
from shinymap.outline import Outline

OUTLINE = Outline.from_dict(
    {
        "a": "M0 0 L40 0 L40 40 L0 40 Z",
        "b": "M50 0 L90 0 L90 40 L50 40 Z",
        "c": "M100 0 L140 0 L140 40 L100 40 Z",
        "_metadata": {"viewBox": "0 0 150 50", "groups": {"g": ["a", "b"]}},
    }
)
REGIONS = ["a", "b", "c"]

# Every level of the cascade, with PARENT in select and hover
AES = aes.ByGroup(
    __all=aes.ByState(
        base=aes.Shape(fill_color="#e2e8f0", stroke_color="#94a3b8", stroke_width=1),
        select=aes.Shape(fill_color="#3b82f6", stroke_width=PARENT.stroke_width + 1),
        hover=aes.Shape(stroke_color="#0f172a", stroke_width=PARENT.stroke_width + 2),
    ),
    g=aes.Shape(fill_color="#fde68a"),
    c=aes.ByState(
        base=aes.Shape(fill_color="#a7f3d0"),
        select=aes.Shape(stroke_color="#065f46"),
    ),
)
SELECTED = {"b": 1, "c": 1}

INDEXED = aes.Indexed(fill_color=["#e2e8f0", "#fecaca", "#ef4444"], stroke_width=[1, 2, 3])
COUNTS = {"a": 2, "b": 1}
# Indexed for group g (a, b) only: c, outside it, shows selection as usual (#162)
GROUP_INDEXED = aes.ByGroup(g=INDEXED)
GROUP_COUNTS = {"a": 2, "c": 1}

# Map(fill_color=...) on an output, and the per-region aes it stands for on an input
FILL = {"a": "#f87171", "c": "#60a5fa"}
FILL_AES = aes.ByGroup(
    __all=AES["__all"],
    g=AES["g"],
    c=aes.ByState(base=aes.Shape(fill_color="#60a5fa"), select=AES["c"].select),
    a=aes.Shape(fill_color="#f87171"),
)
FILL_SELECTED = {"a": 1}

# Every layer, and a line region
LAYERED = Outline.from_dict(
    {
        "_bg": "M0 0 L150 0 L150 60 L0 60 Z",
        "a": "M0 0 L40 0 L40 40 L0 40 Z",
        "b": "M50 0 L90 0 L90 40 L50 40 Z",
        "road": "M0 50 L140 50",
        "_border": "M0 0 L140 0",
        "_label": "M10 10 L30 10 L30 30 Z",
        "_temp": "M100 0 L140 0 L140 40 L100 40 Z",
        "_metadata": {
            "viewBox": "0 0 150 60",
            "underlay": ["_bg"],
            "overlay": ["_border"],
            "annotation": ["_label"],
            "hidden": ["_temp"],
            "lines_as_path": ["road", "_border"],
        },
    }
)
LAYERED_SELECTED = {"a": 1, "road": 1}

# Region IDs that look like integers, which JS objects reorder (#115): drawn as listed
NUMERIC = Outline.from_dict(
    {
        "09": "M0 0 L40 0 L40 40 L0 40 Z",
        "10": "M50 0 L90 0 L90 40 L50 40 Z",
        "2": "M100 0 L140 0 L140 40 L100 40 Z",
        "_metadata": {"viewBox": "0 0 150 50"},
    }
)
NUMERIC_SELECTED = {"2": 1, "10": 1, "09": 1}

# Text: an interactive text region and an annotation label, which get no stroke
# unless one is set (#131); with the default wash, and with a wash that sets only
# part of the text look
TEXT = Outline.from_dict(
    {
        "a": "M0 0 L40 0 L40 40 L0 40 Z",
        "t": [{"type": "text", "x": 70, "y": 20, "text": "t"}],
        "_labels": [{"type": "text", "x": 20, "y": 48, "text": "a"}],
        "_metadata": {"viewBox": "0 0 150 50", "annotation": ["_labels"]},
    }
)
TEXT_WASH = Wash(text=aes.Text(stroke_width=0))

# None means "none" for fill and stroke (#144), in base, select and hover
NONE_AES = aes.ByGroup(
    a=aes.Shape(fill_color=None),
    b=aes.ByState(base=aes.Shape(stroke_color=None), hover=aes.Shape(fill_color=None)),
    c=aes.ByState(select=aes.Shape(fill_color=None, stroke_color="black")),
)

# Stroke widths in screen pixels (#141), in the base, select and hover looks
NSS_AES = aes.ByState(
    base=aes.Shape(stroke_color="#94a3b8", stroke_width=1, non_scaling_stroke=True),
    select=aes.Shape(fill_color="#3b82f6", stroke_width=PARENT.stroke_width + 1),
    hover=aes.Shape(stroke_color="#0f172a", stroke_width=PARENT.stroke_width + 2),
)

# Region and group IDs in snake_case, which the bridge must not turn into
# camelCase (#148): a per-region aes, a group in an Indexed look, a group as a layer
SNAKE = Outline.from_dict(
    {
        "grid_lines": "M0 45 L150 45",
        "new_york": "M0 0 L40 0 L40 40 L0 40 Z",
        "rhode_island": "M50 0 L90 0 L90 40 L50 40 Z",
        "_metadata": {
            "viewBox": "0 0 150 50",
            "groups": {"big_states": ["new_york"], "grid_set": ["grid_lines"]},
            "lines_as_path": ["grid_lines"],
        },
    }
)
SNAKE_AES = aes.ByGroup(rhode_island=aes.Shape(fill_color="#a7f3d0"))
SNAKE_INDEXED = aes.ByGroup(big_states=INDEXED)
SNAKE_LAYERS = {"underlay": ["grid_set"]}
SNAKE_COUNTS = {"new_york": 2, "rhode_island": 1}

# A top-level ByState with no aesthetic switches select and hover off (#149)
OFF_AES = aes.ByState(select=None, hover=None)

SCENARIOS = {
    # name: (outline, input_map kwargs, output_map kwargs, Map kwargs, hover targets)
    "sel": (
        OUTLINE,
        {"mode": "multiple", "aes": AES, "value": SELECTED},
        {"aes": AES},
        {"value": SELECTED},
        REGIONS,
    ),
    "idx": (
        OUTLINE,
        {"mode": Count(aes=INDEXED), "aes": AES, "value": COUNTS},
        {"mode": Display(aes=INDEXED), "aes": AES},
        {"value": COUNTS},
        REGIONS,
    ),
    "gidx": (
        OUTLINE,
        {"mode": Count(aes=GROUP_INDEXED), "aes": AES, "value": GROUP_COUNTS},
        {"mode": Display(aes=GROUP_INDEXED), "aes": AES},
        {"value": GROUP_COUNTS},
        REGIONS,
    ),
    "fill": (
        OUTLINE,
        {"mode": "multiple", "aes": FILL_AES, "value": FILL_SELECTED},
        {"aes": AES},
        {"value": FILL_SELECTED, "fill_color": FILL},
        REGIONS,
    ),
    "lay": (
        LAYERED,
        {"mode": "multiple", "value": LAYERED_SELECTED},
        {},
        {"value": LAYERED_SELECTED},
        ["a", "b", "road"],
    ),
    "num": (
        NUMERIC,
        {"mode": "multiple", "value": NUMERIC_SELECTED},
        {},
        {"value": NUMERIC_SELECTED},
        ["09", "10", "2"],
    ),
    "txt": (TEXT, {"mode": "multiple"}, {}, {}, ["a"]),
    "txw": (TEXT, {"mode": "multiple"}, {}, {}, ["a"], TEXT_WASH),
    "none": (
        OUTLINE,
        {"mode": "multiple", "aes": NONE_AES, "value": SELECTED},
        {"aes": NONE_AES},
        {"value": SELECTED},
        REGIONS,
    ),
    "nss": (
        OUTLINE,
        {"mode": "multiple", "aes": NSS_AES, "value": SELECTED},
        {"aes": NSS_AES},
        {"value": SELECTED},
        REGIONS,
    ),
    "snk": (
        SNAKE,
        {
            "mode": Count(aes=SNAKE_INDEXED),
            "aes": SNAKE_AES,
            "value": SNAKE_COUNTS,
            "layers": SNAKE_LAYERS,
        },
        {"mode": Display(aes=SNAKE_INDEXED), "aes": SNAKE_AES, "layers": SNAKE_LAYERS},
        {"value": SNAKE_COUNTS},
        ["new_york", "rhode_island"],
    ),
    "off": (
        OUTLINE,
        {"mode": "multiple", "aes": OFF_AES, "value": SELECTED},
        {"aes": OFF_AES},
        {"value": SELECTED},
        REGIONS,
    ),
    # A legend of the mode's values beside the map (#124): squares and labels
    "leg": (
        OUTLINE,
        {"mode": Count(aes=INDEXED), "aes": AES, "value": COUNTS, "legend": Legend(title="n")},
        {"mode": Display(aes=INDEXED), "aes": AES, "legend": Legend(title="n")},
        {"value": COUNTS},
        REGIONS,
    ),
}


def scenario_ui(name: str) -> ui.Tag:
    outline, in_kw, out_kw, map_kw, hover, *wash = SCENARIOS[name]
    in_map, out_map = (wash[0].input_map, wash[0].output_map) if wash else (input_map, output_map)
    out = out_map(f"out_{name}", outline, **out_kw)
    stills = [
        ui.div(
            ui.HTML(StillLife(Map(**map_kw), hovered=h, map_id=f"out_{name}").to_svg()),
            id=f"sl-{name}-{h or 'none'}",
        )
        for h in [None, *hover]
    ]
    return ui.div(
        ui.div(in_map(f"in_{name}", outline, **in_kw), style="width:300px"),
        ui.div(out, style="width:300px"),
        *stills,
    )


app_ui = ui.page_fluid(*[scenario_ui(name) for name in SCENARIOS])


def server(input, output, session):
    @render_map
    def out_sel():
        return Map(**SCENARIOS["sel"][3])

    @render_map
    def out_idx():
        return Map(**SCENARIOS["idx"][3])

    @render_map
    def out_gidx():
        return Map(**SCENARIOS["gidx"][3])

    @render_map
    def out_fill():
        return Map(**SCENARIOS["fill"][3])

    @render_map
    def out_lay():
        return Map(**SCENARIOS["lay"][3])

    @render_map
    def out_num():
        return Map(**SCENARIOS["num"][3])

    @render_map
    def out_txt():
        return Map(**SCENARIOS["txt"][3])

    @render_map
    def out_txw():
        return Map(**SCENARIOS["txw"][3])

    @render_map
    def out_none():
        return Map(**SCENARIOS["none"][3])

    @render_map
    def out_nss():
        return Map(**SCENARIOS["nss"][3])

    @render_map
    def out_snk():
        return Map(**SCENARIOS["snk"][3])

    @render_map
    def out_off():
        return Map(**SCENARIOS["off"][3])

    @render_map
    def out_leg():
        return Map(**SCENARIOS["leg"][3])


app = App(app_ui, server)
