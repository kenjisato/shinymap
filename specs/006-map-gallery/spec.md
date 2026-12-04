# 006 Map gallery: map examples in the docs Gallery

Issue: #74, the part still open: "maps appear as one use (click-to-filter,
choropleth)", "map examples after #75". Builds on 004 (the Gallery) and 003 (the
bundled sample maps, `load_sample()`).

## Why

The Gallery leads with non-map apps so newcomers see that shinymap is not a map
library. Maps are still what many people will try first, and the sample maps now ship
with the package, so the Gallery should end with the two map uses #74 names:
clicking regions to filter data, and coloring regions by a value.

## Goals

- Two new Gallery apps, after the four non-map ones, each on a different sample map:

  | Name | Map | What it shows |
  |---|---|---|
  | `park-finder` | `us_states` | Click-to-filter: `input_map(mode="multiple")`; a table of US national parks shows only the parks in the clicked states, and every park when nothing is clicked. A park in several states (e.g. Yellowstone) shows when any of them is clicked. |
  | `prefecture-population` | `japan` | Choropleth: `output_map` colored with `scale_continuous` from an inline dict of the 47 prefectures' populations; clicking a prefecture (`Display(clickable=True)`) shows its English and Japanese name and its population. |

- The Gallery intro says the last apps use the sample maps.
- Each app has an integration test and is in the no-browser-errors test.

## Non-goals

- A legend (a docs gap tracked in #101), maps with your own boundaries (the Maps
  vignette covers mapshaper), the `world` map (the Maps vignette already has a world
  choropleth).
- Re-checking the shinylive.io links and the shinydrag link: both wait for releases.

## Anti-goals

- Data that looks real but is not. Real data cites its source in the app's docstring;
  numbers are checked against that source when the app is written.
- Anything beyond `pip install shinymap`, or work at import time (004's rules hold).

## Decisions

- **Real, small, inline data.** Parks: the national park names and their states, no
  other columns (states are stable and easy to check). Population: the 2020 Census of
  Japan (Statistics Bureau of Japan), rounded to thousands. Both are short enough to
  read in the code.
- **One map each.** `us_states` for the filter (English-speaking default audience),
  `japan` for the choropleth (shows the `"ja"` names and the Okinawa inset).
- **Pictures** follow 004: `park-finder` is drawn with a few states selected;
  `prefecture-population` draws the same `Map(fill_color=...)` the app renders, from
  a module-level variable or function the app also uses.
- **Shinylive.io links.** They install shinymap from PyPI, which is 0.3.0 until 0.4.0
  ships. `load_sample()` is new in 0.4.0, so the two map apps' links fail until then.
  The Gallery page does not say so: the Gallery itself ships with 0.4.0 (as 004
  accepted for its apps), and a note would be stale on release day. The links are
  re-checked after 0.4.0 (still open on #74).

## Left to the builder

- Which parks (all 63, or a subset of at least 15 that includes multi-state parks),
  the table's layout, the colors and palette, the pictures' selected states.
- How the population number is formatted.

## Acceptance

- `shiny run app.py` works for both apps from their directory with only
  `pip install -r requirements.txt` (dev wheel until 0.4.0).
- `park-finder`: on load the table lists every park; clicking one state lists only
  its parks; a multi-state park appears for each of its states.
- `prefecture-population`: every prefecture is colored (no gray "no data" region);
  clicking Tokyo shows "Tokyo", "東京都" and its population.
- `make docs` builds the Gallery page with both apps last, each with picture, code
  and link, and they appear in `llms-full.txt`.
- `make test` and `make lint-python` pass.
