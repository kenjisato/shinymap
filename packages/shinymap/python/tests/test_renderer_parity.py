"""input_map, output_map and StillLife draw the same map the same way (#128).

The layer rules are implemented three times (InputMap.tsx, OutputMap.tsx,
_stilllife.py). Each scenario of apps/app_renderer_parity.py gives the three the
same outline, aes and value; every drawn element, in drawing order, must match.
"""

import pytest
from shiny.pytest import create_app_fixture

app_renderer_parity = create_app_fixture("apps/app_renderer_parity.py")

# scenario: interactive regions in the base layer's drawing order, all hovered in turn
SCENARIOS = {
    "sel": ["a", "b", "c"],
    "idx": ["a", "b", "c"],
    "gidx": ["a", "b", "c"],
    "fill": ["a", "b", "c"],
    "lay": ["a", "b", "road"],
    "num": ["09", "10", "2"],
    "txt": ["a"],
    "txw": ["a"],
    "none": ["a", "b", "c"],
    "nss": ["a", "b", "c"],
    "snk": ["new_york", "rhode_island"],
    "off": ["a", "b", "c"],
    "leg": ["a", "b", "c"],
}
# A shape without fill gets no pointer events inside it, so the browser does not
# hover "none"'s region a when the mouse is at its center
UNHOVERABLE = {("none", "a")}
CASES = [
    (s, h)
    for s, regions in SCENARIOS.items()
    for h in [None, *regions]
    if (s, h) not in UNHOVERABLE
]

_DRAWN = """(sel) => [...document.querySelector(sel + ' svg')
    .querySelectorAll('path,circle,rect,polygon,ellipse,line,text')]
    .map(e => [e.getAttribute('d'), e.getAttribute('fill'), e.getAttribute('fill-opacity'),
               e.getAttribute('stroke'), e.getAttribute('stroke-width'),
               e.getAttribute('vector-effect')])"""


def _drawn(page, selector):
    """Each drawn element as (d, fill, fill-opacity, stroke, stroke-width, vector-effect).

    Numbers are compared as numbers ("1" and "1.0" are the same); a missing
    fill-opacity counts as 1 and a missing stroke as "none", the SVG defaults.
    """

    def num(v, default=None):
        return float(v) if v is not None else default

    return [
        (d, fill, num(op, 1.0), stroke or "none", num(sw), ve)
        for d, fill, op, stroke, sw, ve in page.evaluate(_DRAWN, selector)
    ]


def _hover(page, scenario, map_id, region):
    base = page.locator(f"#{map_id} svg > g").nth(1).locator("path")
    target = base.nth(SCENARIOS[scenario].index(region))
    target.scroll_into_view_if_needed()
    box = target.bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.wait_for_timeout(300)


@pytest.mark.integration
@pytest.mark.parametrize(("scenario", "hovered"), CASES)
def test_renderers_draw_the_same(page, app_renderer_parity, scenario, hovered):
    page.goto(app_renderer_parity.url)
    page.wait_for_selector(f"#out_{scenario} svg path", state="attached", timeout=10000)
    page.wait_for_timeout(1000)

    still = _drawn(page, f"#sl-{scenario}-{hovered or 'none'}")
    for kind in ("in", "out"):
        map_id = f"{kind}_{scenario}"
        if hovered:
            _hover(page, scenario, map_id, hovered)
        else:
            page.mouse.move(0, 0)
            page.wait_for_timeout(300)
        assert _drawn(page, f"#{map_id}") == still, f"{map_id} differs from StillLife"
