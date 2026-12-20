"""Generate the static figures used across the docs site.

Run by Quarto as a pre-render script (see `_quarto.yml`). Every SVG is drawn
by shinymap itself via `Wash.build()` + `StillLife.to_svg()`, so the pictures
always match the library's rendering. Output goes to `images/generated/`
(git-ignored).

"""

import math
from pathlib import Path

from shinymap import Legend, Map, Outline, StillLife, Wash, aes, swatches
from shinymap.mode import Count, Cycle
from shinymap.aes import color
from shinymap.aes.color import (
    HUE_CYCLE_4,
    SEQUENTIAL_BLUE,
    scale_continuous,
    scale_diverging,
    scale_qualitative,
    scale_sequential,
)
from shinymap import default_wash  # the look users get by default
from shinymap.outline import load_sample

OUT = Path(__file__).parent / "images" / "generated"

# ---------------------------------------------------------------------------
# Outlines
# ---------------------------------------------------------------------------


def hex_paths(
    cols: int, rows: int, r: float = 10.0, x0: float = 1, y0: float = 1, gap: float = 0
):
    """Pointy-top hexagon tiling: any SVG paths work, not just maps.

    ``gap`` shrinks each hexagon (as a share of r), so neighbors do not share an edge.
    """
    w = math.sqrt(3) * r
    regions: dict[str, list[str]] = {}
    for row in range(rows):
        for col in range(cols):
            cx = x0 + w * (col + 0.5 * (row % 2)) + w / 2
            cy = y0 + 1.5 * r * row + r
            pts = [
                (
                    cx + r * (1 - gap) * math.cos(math.radians(30 + 60 * k)),
                    cy + r * (1 - gap) * math.sin(math.radians(30 + 60 * k)),
                )
                for k in range(6)
            ]
            regions[f"r{row * cols + col}"] = [
                "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z"
            ]
    width = x0 + w * (cols + 0.5) + 1
    height = y0 + 1.5 * r * (rows - 1) + 2 * r + 1
    return regions, width, height


def hex_grid(cols: int = 5, rows: int = 4, gap: float = 0, **metadata) -> Outline:
    regions, w, h = hex_paths(cols, rows, gap=gap)
    return Outline.from_dict(
        {**regions, "_metadata": {"viewBox": f"0 0 {w:.1f} {h:.1f}", **metadata}}
    )


HEX = hex_grid()
IDS = list(HEX.regions)

# Two groups (top two rows / bottom two rows) for the ByGroup figures
HEX_GROUPS = hex_grid(groups={"north": IDS[:10], "south": IDS[10:]})

# Overlapping groups: the top two rows and the right two columns. With a gap, so
# east's thick outline is not half covered by a neighbor drawn after it
EAST = [rid for i, rid in enumerate(IDS) if i % 5 >= 3]
HEX_OVERLAP = hex_grid(gap=0.2, groups={"north": IDS[:10], "east": EAST})

# Hex grid with an underlay background and an open path ("river") on top
_regions, _w, _h = hex_paths(5, 4, x0=6, y0=6)
_W, _H = _w + 5, _h + 5
LAYERED = Outline.from_dict(
    {
        "_background": [f"M0 0 H{_W:.1f} V{_H:.1f} H0 Z"],
        **_regions,
        "_river": [
            f"M2 {_H * 0.75:.1f} C{_W * 0.3:.1f} {_H * 0.2:.1f} {_W * 0.6:.1f} {_H:.1f} {_W - 2:.1f} {_H * 0.3:.1f}"
        ],
        "_metadata": {"viewBox": f"0 0 {_W:.1f} {_H:.1f}"},
    }
).move_layer("underlay", "_background")

# ---------------------------------------------------------------------------
# Washes
# ---------------------------------------------------------------------------

WASH = Wash(
    shape=aes.ByState(
        base=aes.Shape(fill_color="gainsboro", stroke_color="white", stroke_width=1.5),
        select=aes.Shape(
            fill_color="royalblue", stroke_color="navy", stroke_width=1.5
        ),
        hover=aes.Shape(stroke_color="black", stroke_width=2.5),
    ),
    line=aes.Line(stroke_color="dodgerblue", stroke_width=2.5),
)

CYCLE_COLORS = HUE_CYCLE_4  # Cycle(n=4)
COUNT_COLORS = SEQUENTIAL_BLUE


def save(
    name: str, outline: Outline = HEX, wash=WASH, *, hovered=None, **build
) -> None:
    builder = wash.build(outline, **build)
    write(name, StillLife(builder, hovered=hovered))


def save_map(name: str, outline: Outline = HEX, wash=WASH, **map_args) -> None:
    """Draw ``Map(outline, **map_args)``, as ``@render_map`` returns it."""
    write(name, StillLife(Map(outline, **map_args), wash=wash))


def write(name: str, pic: StillLife) -> None:
    # fit=True: no fixed size in viewBox units, so the page decides the size
    pic.to_svg(OUT / f"{name}.svg", fit=True)


def fills(colors: dict[str, str]) -> aes.ByGroup:
    return aes.ByGroup(**{rid: aes.Shape(fill_color=c) for rid, c in colors.items()})


# ---------------------------------------------------------------------------
# Figures, by page
# ---------------------------------------------------------------------------


def home() -> None:
    save("single", value={"r7": 1})
    save("multiple", value={"r1": 1, "r8": 1, "r12": 1, "r16": 1})
    save("hover", value={"r11": 1}, hovered="r12")
    counts = {rid: (i * 7) % 6 for i, rid in enumerate(IDS)}
    save("choropleth", aes=fills(scale_sequential(counts, IDS, max_count=5)))


def getting_started() -> None:
    # Same outline as the code on the page, with the library's default look
    outline = Outline.from_dict(
        {
            "region_a": [{"type": "rect", "x": 10, "y": 10, "width": 30, "height": 30}],
            "region_b": [{"type": "rect", "x": 50, "y": 10, "width": 30, "height": 30}],
            "region_c": [{"type": "rect", "x": 30, "y": 50, "width": 30, "height": 30}],
            "_metadata": {"viewBox": "0 0 100 100"},
        }
    )
    save("gs-before", outline, default_wash)
    save("gs-hover", outline, default_wash, hovered="region_b")
    save("gs-after", outline, default_wash, value={"region_b": 1})


def modes() -> None:
    save("mode-single", value={"r7": 1})
    save("mode-multiple", value={"r1": 1, "r8": 1, "r12": 1, "r16": 1})
    cycle = {rid: (i * 3) % 4 for i, rid in enumerate(IDS)}
    save(
        "mode-cycle",
        mode=Cycle(n=4, aes=aes.Indexed(fill_color=CYCLE_COLORS)),
        value=cycle,
    )
    count = {"r2": 1, "r6": 3, "r7": 5, "r8": 2, "r12": 4, "r13": 1}
    save(
        "mode-count",
        mode=Count(aes=aes.Indexed(fill_color=COUNT_COLORS)),
        aes=aes.Shape(stroke_color="silver", stroke_width=0.75),  # count 0 is near white
        value=count,
    )


def aesthetics() -> None:
    # Swatches: check a look (default hover), fix it, check again
    mode = Cycle(n=4, aes=aes.Indexed(fill_color=CYCLE_COLORS))
    (OUT / "swatches-cycle-default.svg").write_text(swatches(mode).to_svg())
    look = aes.ByState(hover=aes.Shape(stroke_color="black", stroke_width=2))
    (OUT / "swatches-cycle.svg").write_text(swatches(mode, aes=look).to_svg())

    # ByState: the same region in each state
    save("state-base")
    save("state-hover", hovered="r7")
    save("state-select", value={"r7": 1})

    # Your own wash: Wash() starts blank; default_wash.glaze() keeps the default look
    one_color = aes.Shape(fill_color="aliceblue")
    blank = Wash(shape=one_color).swatches("single")
    (OUT / "swatches-wash-blank.svg").write_text(blank.to_svg())
    glazed = default_wash.glaze(shape=one_color).swatches("single")
    (OUT / "swatches-wash-glaze.svg").write_text(glazed.to_svg())

    # ByGroup: groups come from the outline's metadata
    save(
        "bygroup",
        HEX_GROUPS,
        aes=aes.ByGroup(
            north=aes.Shape(fill_color="khaki"),
            south=aes.Shape(fill_color="lightblue"),
        ),
    )

    # A region in two groups: properties merge; on conflict the later-written wins
    north = aes.Shape(fill_color="khaki")
    east = aes.Shape(fill_color="lightblue", stroke_color="black", stroke_width=2.5)
    save("groups-east-last", HEX_OVERLAP, aes=aes.ByGroup(north=north, east=east))
    save("groups-north-last", HEX_OVERLAP, aes=aes.ByGroup(east=east, north=north))

    # Precedence: each step adds a more specific entry on top of the last
    steps = [
        ("prec-1-wash", aes.ByGroup()),
        ("prec-2-all", aes.ByGroup(__all=aes.Shape(fill_color="lightsteelblue"))),
        (
            "prec-3-group",
            aes.ByGroup(
                __all=aes.Shape(fill_color="lightsteelblue"),
                north=aes.Shape(fill_color="khaki"),
            ),
        ),
        (
            "prec-4-region",
            aes.ByGroup(
                __all=aes.Shape(fill_color="lightsteelblue"),
                north=aes.Shape(fill_color="khaki"),
                r7=aes.Shape(fill_color="lightcoral"),
            ),
        ),
    ]
    for name, a in steps:
        save(name, HEX_GROUPS, aes=a)

    # Color scales
    counts = {rid: (i * 7) % 6 for i, rid in enumerate(IDS)}
    save("scale-sequential", aes=fills(scale_sequential(counts, IDS, max_count=5)))
    data = {rid: 10.0 + (i * 37) % 90 for i, rid in enumerate(IDS) if i % 9 != 4}
    save("scale-continuous", aes=fills(scale_continuous(data, IDS, vmin=0, vmax=100)))
    values = {rid: (i % 5) - 2.0 for i, rid in enumerate(IDS)}
    save("scale-diverging", aes=fills(scale_diverging(values, IDS)))
    cats = {rid: ["A", "B", "C", None][i % 4] for i, rid in enumerate(IDS)}
    save("scale-qualitative", aes=fills(scale_qualitative(cats, IDS)))

    # Static pictures: the same Map(...) as @render_map, following the output_map()
    WASH.output_map(
        "result", HEX_GROUPS, aes=aes.ByGroup(north=aes.Shape(stroke_color="black"))
    )
    rates = {rid: 10.0 + (i * 37) % 90 for i, rid in enumerate(IDS) if i % 9 != 4}
    colors = scale_continuous(rates, IDS, vmin=0, vmax=100)
    write("still-from-map", StillLife(Map(fill_color=colors), map_id="result"))

    # Legends: a value scale, categories, an input's values
    save_map("legend-continuous", fill_color=colors, legend=Legend(title="Rate (%)"))
    labels = {0: "none", 50: "half", 100: "all"}
    save_map(
        "legend-continuous-labels",
        fill_color=colors,
        legend=Legend(title="Rate", labels=labels, side="bottom"),
    )
    parties = scale_qualitative(cats, IDS)
    save_map("legend-qualitative", fill_color=parties, legend=Legend(title="Party"))
    cycle = Cycle(n=3, aes=aes.Indexed(fill_color=["whitesmoke", "gold", "tomato"]))
    save(
        "legend-cycle",
        mode=cycle,
        value={"r1": 1, "r7": 2, "r8": 2, "r12": 1},
        legend=Legend(title="Visited?", labels=["never", "want to", "been"]),
    )


PALETTES = [
    "QUALITATIVE",
    "SEQUENTIAL_BLUE",
    "SEQUENTIAL_GREEN",
    "SEQUENTIAL_ORANGE",
    "BINARY_TOGGLE",
    "BINARY_GREEN",
    "BINARY_RED",
    "HUE_CYCLE_4",
    "SENTIMENT_3",
    "PRIORITY_5",
    "LIKERT_5",
]


def palettes() -> None:
    # One row of squares per palette, all on the same 7-square canvas so the
    # swatches line up at the same size on the page
    for name in PALETTES:
        colors = getattr(color, name)
        squares = {
            f"c{i}": [
                {"type": "rect", "x": 1 + 22 * i, "y": 1, "width": 20, "height": 20}
            ]
            for i in range(len(colors))
        }
        outline = Outline.from_dict({**squares, "_metadata": {"viewBox": "0 0 155 22"}})
        # A gray outline keeps near-white colors visible on the page
        swatch = aes.ByGroup(
            **{
                f"c{i}": aes.Shape(
                    fill_color=c, stroke_color="lightgray", stroke_width=1
                )
                for i, c in enumerate(colors)
            }
        )
        save(f"palette-{name.lower().replace('_', '-')}", outline, aes=swatch)


def layers() -> None:
    bg = aes.ByGroup(
        _background=aes.Shape(fill_color="lightcyan", stroke_color="lightcyan")
    )
    lined = LAYERED.path_as_line("_river").move_layer("overlay", "_river")
    base_only = Outline.from_dict(
        {k: v for k, v in LAYERED.to_dict().items() if k != "_river"}
    )
    underlay_only = Outline.from_dict(
        {
            "_background": LAYERED.to_dict()["_background"],
            "_metadata": LAYERED.to_dict()["_metadata"],
        }
    ).move_layer("underlay", "_background")

    save("layer-1-underlay", underlay_only, aes=bg)
    save("layer-2-base", base_only, aes=bg)
    save("layer-3-overlay", lined, aes=bg)
    save("layer-4-select", lined, aes=bg, value={"r7": 1, "r8": 1})
    save("layer-5-hover", lined, aes=bg, value={"r7": 1, "r8": 1}, hovered="r12")

    # Annotation: a marker on the hovered region stays above the hover outline
    w = math.sqrt(3) * 10
    pin = {"type": "circle", "cx": 6 + 2 * w + w / 2, "cy": 6 + 30 + 10, "r": 3.5}
    pinned = Outline.from_dict({**lined.to_dict(), "_pin": [pin]})
    pinned = pinned.path_as_line("_river").move_layer("overlay", "_river")
    pinned = pinned.move_layer("annotation", "_pin")
    save(
        "layer-6-annotation",
        pinned,
        aes=aes.ByGroup(
            _background=aes.Shape(fill_color="lightcyan", stroke_color="lightcyan"),
            _pin=aes.Shape(
                fill_color="darkorange", stroke_color="white", stroke_width=1
            ),
        ),
        value={"r7": 1, "r8": 1},
        hovered="r12",
    )

    # The same open path without and with path_as_line()
    save("line-as-shape", LAYERED.move_layer("overlay", "_river"), aes=bg)
    save("line-as-line", lined, aes=bg)


def maps() -> None:
    us = load_sample("us_states")
    save("maps-us-states", us, default_wash, value={"TX": 1})

    world = load_sample("world")
    world_ids = list(world.main_regions())
    # Made-up values, only to show the join by ISO code
    sample = {"USA": 80, "CHN": 62, "IND": 35, "BRA": 28, "DEU": 55, "JPN": 48, "AUS": 20}
    colors = scale_continuous(sample, world_ids, vmin=0, vmax=100)
    save("maps-world-choropleth", world, default_wash, aes=fills(colors))


def japan() -> None:
    import runpy

    from shinymapjp import prefectures, tile_grid

    gallery = Path(__file__).parent.parent / "packages/shinymap/python/examples/gallery"
    population = runpy.run_path(str(gallery / "prefecture-population" / "app.py"))["POPULATION"]
    logs = {code: math.log10(n) for code, n in population.items()}
    colors = scale_continuous(logs, list(population), palette=color.SEQUENTIAL_BLUE[:5])
    labels = {math.log10(n): t for n, t in [(1e6, "1M"), (3e6, "3M"), (1e7, "10M")]}
    legend = Legend(title="Population", labels=labels)
    for shape in ("square", "hex"):
        grid = tile_grid(shape)
        save_map(f"tile-grid-{shape}", grid, default_wash, fill_color=colors, legend=legend)
    save_map("prefectures", prefectures(), default_wash, fill_color=colors, legend=legend)


def municipalities() -> None:
    from shinymapjp import municipalities as load

    save("municipalities-osaka", load("27"), default_wash, value={"27128": 1})

    kyushu = load(["40", "41", "42", "43", "44", "45", "46"])
    kyushu = kyushu.update_metadata({"viewBox": "735 1290 270 350"})
    by_pref = dict(zip(["40", "41", "42", "43", "44", "45", "46"], color.QUALITATIVE))
    colors = {rid: by_pref[rid[:2]] for rid in kyushu.main_regions()}
    save("municipalities-kyushu", kyushu, default_wash, aes=fills(colors))

    osaka = load("27", wards="special")
    wholes = {rid: "orange" for rid in osaka.metadata["wards"]}
    save("municipalities-osaka-special", osaka, default_wash, aes=fills(wholes))

    save("municipalities-tokyo", load("13"), default_wash)

    from shinymap.outline import Regions
    from shinymapjp import prefectures

    kyushu_prefs = prefectures(list(by_pref), source="n03")
    kyushu_prefs = kyushu_prefs.update_metadata({"viewBox": "735 1290 270 350"})
    save("municipalities-prefectures-kyushu", kyushu_prefs, default_wash, aes=fills(by_pref))

    kinki = ["25", "26", "27", "28", "29", "30"]
    cities = load(kinki)
    borders = prefectures(kinki, source="n03")
    lines = {f"_pref_{code}": borders.regions[code] for code in kinki}
    with_borders = (
        Outline(regions=Regions({**cities.regions, **lines}), metadata=cities.metadata)
        .set_overlays(list(lines))
        .path_as_line(*lines)
    )
    look = aes.ByGroup(__line=aes.Line(stroke_color="black", stroke_width=1.5))
    save("municipalities-borders-kinki", with_borders, default_wash, aes=look)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    home()
    getting_started()
    modes()
    aesthetics()
    palettes()
    layers()
    maps()
    japan()
    municipalities()


if __name__ == "__main__":
    main()
