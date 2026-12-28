# API: shinymapjp.municipalities

```python
from collections.abc import Sequence
from shinymapjp import municipalities

def municipalities(
    pref: str | Sequence[str],
    *,
    distant_islands: Literal["inset", "in_place", "omit"] = "inset",
    wards: Literal["all", "special", "none"] = "all",
) -> Outline: ...
```

- `pref`: JIS X 0401 code, `"01"`–`"47"`, or a list of them (order does not matter). Anything else, an empty list, or a repeated code raises `ValueError` naming the valid codes.
- `distant_islands`: placement of distant island groups (FR-011). Other islands, such as Tsushima, are ordinary municipalities and always stay in place; the name says so (user's decision, 2026-12-15, replacing `islands`). Only Tokyo (`"13"`), Kagoshima (`"46"`) and Okinawa (`"47"`) have them; for the other prefectures all three values return the same map.
  - `"inset"`: each group moved next to the mainland, inside a frame (`_inset_frames` overlay).
  - `"in_place"`: true positions, no frames.
  - `"omit"`: municipalities wholly in a distant group are not regions.
  - With a list, `"inset"` moves Tokyo's groups only, south of the Boso Peninsula and clear of Chiba; Kagoshima's and Okinawa's stay in place. A list without 13 gives the same map for `"inset"` and `"in_place"`.
- `wards`: which wards are regions (FR-013); codes match e-Stat's.
  - `"all"`: designated cities as their wards (`"27128"`), Tokyo's special wards each (`"13101"`).
  - `"special"`: each designated city one region (`"27100"` 大阪市); special wards each.
  - `"none"`: designated cities whole; Tokyo's 23 special wards one region, `"13100"` 特別区部.
- Returns a new `Outline` on each call.

All maps share one coordinate system (1 unit = 1 km), so `municipalities("27").viewbox()` is Osaka's extent inside any map that includes Osaka.

Regions: IDs are 5-digit 地方公共団体コード (`"27128"`). With `wards="all"`, a designated city appears as its wards, never as the city itself.

Metadata (in addition to `viewBox`, overlays):

| Key | Value |
|---|---|
| `names` | `{"ja": {code: "大阪市中央区", …}}` |
| `source` | `国土数値情報（行政区域データ） 2026年版` |
| `source_url` | `https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html` |
| `edition` | `2026-01-01` |
| `license` | `CC BY 4.0` |
| `credit` | the FR-005 credit line |
| `id_scheme` | `地方公共団体コード (5 digits, no check digit)` |
| `island_groups` | `{group name: [codes]}`, for the three prefectures, in maps that include them |
| `wards` | `{parent code: [ward codes]}` for the designated cities (and 13100) in the map, whatever `wards` is |
| `generated_by` | `scripts/municipalities/build.sh (mapshaper 0.8.13)` |

Example (the docs page has the full app):

```python
from shinymapjp import municipalities

osaka = municipalities("27")
osaka.metadata["names"]["ja"]["27128"]          # '大阪市中央区'
tokyo = municipalities("13", distant_islands="omit")    # 23 wards, Tama, no Izu/Ogasawara
kinki = municipalities(["25", "26", "27", "28", "29", "30"])  # 245 regions
osaka_view = osaka.viewbox()                    # view_box= that zooms kinki to Osaka
municipalities("27", wards="special")          # 大阪市 27100 and 堺市 27140 whole, 43 regions
municipalities("13", wards="none")             # 特別区部 13100 as one region
app_ui = ui.page_fixed(output_map("pop_map", osaka))
```
