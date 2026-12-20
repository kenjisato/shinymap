# prefectures

``` python
prefectures(pref=None, *, source='natural_earth', distant_islands=None)
```

Japan’s prefectures at their true shapes.

Region IDs are JIS X 0401 codes (`"01"` to `"47"`), and `outline.metadata["names"]` maps each ID to its name in `"en"` and `"ja"`, as in `tile_grid()` and `municipalities()`, so data keyed by code works on all of them. The map has no labels: Tokyo or Kagawa are too small for text. Use `tile_grid()` for labels, or for equal areas.

Two sources:

- `"natural_earth"` (default): shinymap’s `japan` sample map, Natural Earth 1:10m (public domain), all 47 prefectures with Okinawa and Kagoshima’s Amami Islands in an inset frame. Light, and needs no credit. It takes no `pref` or `distant_islands`.
- `"n03"`: the prefectures dissolved from the municipality maps (国土数値情報 N03, 2026 edition, CC BY 4.0), in the same coordinates. Borders lie exactly on the municipalities’ outer borders, and for the same `pref` and `distant_islands` the view box equals `municipalities()`’s, so one view fits both, and the prefecture lines can be drawn over a municipality map. Show the credit in `outline.metadata["credit"]` when you publish the map (see `municipalities()`).

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| pref | str \| Sequence\[str\] \| None | For `source="n03"`: a prefecture code, or a list of codes; `None` (the default) means all 47. | `None` |
| source | Source | `"natural_earth"` or `"n03"`, as above. | `'natural_earth'` |
| distant_islands | DistantIslands \| None | For `source="n03"`: where Tokyo’s, Kagoshima’s and Okinawa’s distant island groups go, as in `municipalities()`: `"inset"` (the default), `"in_place"` or `"omit"`. The groups stay part of their prefecture’s region. | `None` |

## Returns

| Name | Type    | Description                 |
|------|---------|-----------------------------|
|      | Outline | A new Outline on each call. |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | An unknown source; `pref` or `distant_islands` with the Natural Earth source; or input `municipalities()` would refuse. |

## Examples

``` pycon
>>> from shinymapjp import municipalities, prefectures
>>> outline = prefectures()
>>> len(outline.main_regions()), outline.metadata["names"]["ja"]["13"]
(47, '東京都')
>>> kyushu = prefectures(["40", "41", "42", "43", "44", "45", "46"], source="n03")
>>> kyushu.metadata["names"]["ja"]["40"], len(kyushu.main_regions())
('福岡県', 7)
>>> kyushu.viewbox() == municipalities(["40", "41", "42", "43", "44", "45", "46"]).viewbox()
True
```
