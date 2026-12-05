# Tasks: 006 Map gallery

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Each task is one `task/T00N-…`
branch and one PR into `feature/006-map-gallery`. Gates before review:
`make lint-python`, `make format-python`, `make test`, `make docs`.

Paths: `examples/` = `packages/shinymap/python/examples/`,
`tests/` = `packages/shinymap/python/tests/`.

---

## T001 park-finder

**Files:** create `examples/gallery/park-finder/{app.py,requirements.txt}`; modify
`docs/_gallery.py` (`PICTURES`, `INTRO`), `tests/test_gallery.py`.

App: `states = load_sample("us_states")`; `PARKS: dict[str, tuple[str, ...]]` (park →
USPS codes, from the NPS list, cited in the docstring; ≥ 15 incl. Yellowstone,
Great Smoky Mountains, Death Valley); `input_map("states", states, mode="multiple")`;
a table `#parks` (park, states) of the parks in any selected state, every park when
none is selected; a line above it saying which states filter it, or "all states".

- [X] Test `test_park_finder_filters_by_state` (integration): on load `#parks` has
  one row per park; click Wyoming → only Wyoming parks, Yellowstone among them; click
  Montana too → Yellowstone listed once. Region index from
  `list(load_sample("us_states").main_regions()).index(id)` (check against the page).
- [X] Run: fails. Write the app. Run: passes; `test_examples.py` gallery import passes.
- [X] Add `gallery/park-finder/app.py` to `test_gallery_app_has_no_browser_errors`.
- [X] `PICTURES["park-finder"]`: `default_wash.build(g["states"], value={"CA": 1, "UT": 1})`
  (with the app's aes if it sets one). `INTRO`: one sentence that the last apps use
  the sample maps that come with shinymap.
- [X] `make docs`: the app is after flowchart with picture, link, code; it is in
  `docs/_site/llms-full.txt`.
- [X] Commit `docs: park-finder gallery app (click-to-filter on a map)`.

## T002 prefecture-population

**Files:** create `examples/gallery/prefecture-population/{app.py,requirements.txt}`;
modify `docs/_gallery.py` (`PICTURES`), `tests/test_gallery.py`.

App: `japan = load_sample("japan")`; `POPULATION: dict[str, int]` (JIS code → people,
2020 Census, rounded to thousands, source cited); module-level
`colors = scale_continuous({code: log10(n)}, list(japan.main_regions()))` (log scale, approved on
review: on a linear scale Tokyo leaves the rest one pale color);
`output_map("pop_map", japan, mode=Display(clickable=True))`, `@render_map` returns
`Map(fill_color=colors)`; clicking shows `#about`: English name, Japanese name and
population (e.g. "Tokyo (東京都): 14,048,000"); before a click, a hint.

- [X] Check every population value against the official 2020 Census table; the sum is
  about 126,146,000. Record the table's URL in the docstring.
- [X] Tests: `test_prefecture_population_colors_every_prefecture` (unit: `set(colors)`
  equals `set(japan.main_regions())`, 47 IDs, all in `POPULATION`);
  `test_prefecture_population_click_shows_value` (integration: click Tokyo `"13"` →
  `#about` contains "Tokyo", "東京都" and its number).
- [X] Run: fails. Write the app. Run: passes.
- [X] Add the app to `test_gallery_app_has_no_browser_errors`.
- [X] `PICTURES["prefecture-population"]`: `StillLife(Map(fill_color=g["colors"]), map_id="pop_map")`
  as the flowchart entry does (check what `map_id` needs).
- [X] `make docs`: the app is last with picture, link, code; in `llms-full.txt`.
- [X] Commit `docs: prefecture-population gallery app (choropleth)`.
