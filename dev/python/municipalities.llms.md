# municipalities

``` python
municipalities(pref, *, distant_islands='inset', wards='all')
```

The municipalities (市区町村) of one prefecture, or of several, as one map.

Each region is a municipality, keyed by its 5-digit 地方公共団体コード (`"27128"` for 大阪市中央区). `outline.metadata["names"]["ja"]` maps each code to its name. Boundaries are as of 2026-01-01.

`wards` says which wards are regions, matching e-Stat’s municipal levels:

- `"all"`: a designated city’s wards (`"27128"`) and Tokyo’s special wards (`"13101"`) are each a region; the designated city itself is not.
- `"special"`: each designated city is one region (`"27100"` 大阪市); Tokyo’s special wards stay separate, since each is a municipality.
- `"none"`: designated cities whole, and Tokyo’s 23 special wards one region, `"13100"` 特別区部.

`outline.metadata["wards"]` lists each whole’s ward codes (`{"27100": [...]}`), to sum ward-level data to the city.

All maps share one coordinate system, so a list of neighboring prefectures joins along their borders, and `municipalities("27").viewbox()` is the `view_box` that zooms a larger map containing Osaka to Osaka.

Tokyo, Kagoshima and Okinawa have distant island groups (listed in `outline.metadata["island_groups"]`), placed by `distant_islands`:

- `"inset"`: each group moved near the mainland inside a frame. Tokyo’s groups are drawn smaller, and its inset map leaves out Minamitorishima. In a list, only Tokyo’s groups move, south of the Boso Peninsula and clear of Chiba; Kagoshima’s and Okinawa’s stay where they are.
- `"in_place"`: everything where it is.
- `"omit"`: the municipalities of the island groups are not regions.

For other prefectures all three give the same map.

Source: 「国土数値情報（行政区域データ）」（国土交通省）をもとに shinymapjp 作成 （2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）. The full credit line is `outline.metadata["credit"]`; show it when you publish a map. The data is CC BY 4.0. The maps are simplified illustrations, not for surveying or anything that needs positional accuracy.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| pref | str \| Sequence\[str\] | A JIS X 0401 prefecture code, `"01"` to `"47"`, or a list of them. | *required* |
| distant_islands | DistantIslands | Placement of distant island groups. | `'inset'` |
| wards | Wards | Which wards are regions. | `'all'` |

## Returns

| Name | Type    | Description                 |
|------|---------|-----------------------------|
|      | Outline | A new Outline on each call. |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | For an unknown code, an empty list, a repeated code, an unknown `distant_islands` or `wards`. |

## Examples

``` pycon
>>> from shinymapjp import municipalities
>>> osaka = municipalities("27")
>>> len(osaka.main_regions())
72
>>> osaka.metadata["names"]["ja"]["27128"]
'大阪市中央区'
>>> kinki = municipalities(["25", "26", "27", "28", "29", "30"])
>>> len(kinki.main_regions())
245
>>> osaka_cities = municipalities("27", wards="special")
>>> osaka_cities.metadata["names"]["ja"]["27100"], len(osaka_cities.main_regions())
('大阪市', 43)
```
