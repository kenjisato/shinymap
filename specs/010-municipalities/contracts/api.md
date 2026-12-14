# API: shinymapjp.municipalities

```python
from collections.abc import Sequence
from shinymapjp import municipalities

def municipalities(
    pref: str | Sequence[str],
    *,
    islands: Literal["inset", "in_place", "omit"] = "inset",
) -> Outline: ...
```

- `pref`: JIS X 0401 code, `"01"`–`"47"`, or a list of them (order does not matter). Anything else, an empty list, or a repeated code raises `ValueError` naming the valid codes.
- `islands`: placement of distant island groups (FR-011). Only Tokyo (`"13"`), Kagoshima (`"46"`) and Okinawa (`"47"`) have them; for the other prefectures all three values return the same map.
  - `"inset"`: each group moved next to the mainland, inside a frame (`_inset_frames` overlay).
  - `"in_place"`: true positions, no frames.
  - `"omit"`: municipalities wholly in a distant group are not regions.
  - With a list: `"inset"` raises `ValueError` if the list includes 13, 46 or 47 (insets are single-prefecture); otherwise it equals `"in_place"`.
- Returns a new `Outline` on each call.

All maps share one coordinate system (1 unit = 1 km), so `municipalities("27").viewbox()` is Osaka's extent inside any map that includes Osaka.

Regions: IDs are 5-digit 地方公共団体コード (`"27128"`); wards of designated cities, never the city itself.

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
| `generated_by` | `scripts/municipalities/build.sh (mapshaper 0.8.13)` |

Example (the docs page has the full app):

```python
from shinymapjp import municipalities

osaka = municipalities("27")
osaka.metadata["names"]["ja"]["27128"]          # '大阪市中央区'
tokyo = municipalities("13", islands="omit")    # 23 wards, Tama, no Izu/Ogasawara
kinki = municipalities(["25", "26", "27", "28", "29", "30"])  # 245 regions
osaka_view = osaka.viewbox()                    # view_box= that zooms kinki to Osaka
app_ui = ui.page_fixed(output_map("pop_map", osaka))
```
