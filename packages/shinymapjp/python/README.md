# shinymapjp

Japan's prefectures and municipalities for [shinymap](https://github.com/kenjisato/shinymap),
one function per map style:

- `tile_grid()`: one equal cell per prefecture, placed roughly where it is, with
  Hokkaido, Honshu, Shikoku, Kyushu and Okinawa apart. Squares or hexagons; labels in
  Japanese, English or none.
- `prefectures()`: the prefectures at their true shapes, with Okinawa and Kagoshima's
  Amami Islands in an inset frame (shinymap's `japan` sample map). `prefectures(pref)` gives them
  from the municipality data instead: the same coordinates and borders as
  `municipalities(pref)`, so one view fits both and the prefecture lines can be drawn
  over a municipality map.
- `municipalities(pref)`: the municipalities (市区町村) of one prefecture, or of a list
  of prefectures as one map, keyed by 5-digit 地方公共団体コード. Designated cities are
  drawn by ward; `wards="special"` draws each as one city, and `wards="none"` also
  joins Tokyo's 23 special wards into 特別区部 (`"13100"`), matching e-Stat's levels.
  Tokyo, Kagoshima and Okinawa put their distant islands in framed insets by default
  (`distant_islands="in_place"` or `"omit"` for the other placements).
  `prefecture_borders=True` draws the prefecture outlines over the map as lines.
- `municipality_codes(pref)`: the codes at every level as rows (code, prefecture, name,
  and a ward's city), for joining e-Stat tables.

```python
from shinymap import input_map
from shinymapjp import prefectures, tile_grid

input_map("pref", tile_grid(), mode="single")   # value: "13" for Tokyo
input_map("pref", prefectures(), mode="single")  # same IDs, true shapes

from shinymapjp import municipalities

input_map("city", municipalities("27"), mode="single")    # value: "27128" for 大阪市中央区
kinki = municipalities(["25", "26", "27", "28", "29", "30"])  # one map, 245 regions
municipalities("27", wards="special")                     # 大阪市 "27100", 堺市 "27140"
prefectures(["25", "26", "27", "28", "29", "30"])  # Kinki, same view as kinki
```

Region IDs are the JIS X 0401 prefecture codes `"01"` to `"47"` on both prefecture
maps, so data keyed by code works on either; a clicked prefecture's code is also the
argument to `municipalities()`. See [Japan Maps](https://kenjisato.github.io/shinymap/vignettes/japan.html)
in the shinymap docs.

The tile grid is drawn for this package from cell positions and uses no survey or map
data; it is MIT licensed, like the package. The true shapes are from Natural Earth
1:10m (public domain).

The municipality maps, and `prefectures(source="n03")`, are made from
国土数値情報（行政区域データ）, 2026 edition. Show this credit (also in `outline.metadata["credit"]`) when you publish a map made with them:

> 「国土数値情報（行政区域データ）」（国土交通省）（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html）をもとに shinymapjp 作成（2026年1月1日時点、加工あり）（測量法に基づく国土地理院長承認（複製）R 7JHf 351）

They are simplified illustrations, not for surveying or anything that needs positional
accuracy. The municipality data is licensed CC BY 4.0 (see its NOTICE); the code is MIT.
