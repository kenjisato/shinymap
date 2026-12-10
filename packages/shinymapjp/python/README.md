# shinymapjp

Japan's 47 prefectures as a tile grid for [shinymap](https://github.com/kenjisato/shinymap):
one equal cell per prefecture, placed roughly where it is, with Hokkaido, Honshu,
Shikoku, Kyushu and Okinawa apart. Squares or hexagons; labels in Japanese, English or
none.

```python
from shinymap import input_map
from shinymapjp import tile_grid

input_map("pref", tile_grid(), mode="single")   # value: "13" for Tokyo
```

Region IDs are the JIS X 0401 prefecture codes `"01"` to `"47"`, the same as shinymap's
`japan` sample map. See the docs page "Japan Tile Grid".

The grid is drawn for this package from cell positions and uses no survey or map data.
MIT licensed.
