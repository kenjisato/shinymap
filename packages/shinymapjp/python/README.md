# shinymapjp

Japan's 47 prefectures for [shinymap](https://github.com/kenjisato/shinymap), one
function per map style:

- `tile_grid()`: one equal cell per prefecture, placed roughly where it is, with
  Hokkaido, Honshu, Shikoku, Kyushu and Okinawa apart. Squares or hexagons; labels in
  Japanese, English or none.
- `prefectures()`: the prefectures at their true shapes, with Okinawa in an inset
  frame (shinymap's `japan` sample map).

```python
from shinymap import input_map
from shinymapjp import prefectures, tile_grid

input_map("pref", tile_grid(), mode="single")   # value: "13" for Tokyo
input_map("pref", prefectures(), mode="single")  # same IDs, true shapes
```

Region IDs are the JIS X 0401 prefecture codes `"01"` to `"47"` on both maps, so data
keyed by code works on either. See [Japan Prefecture Maps](https://kenjisato.github.io/shinymap/vignettes/japan.html)
in the shinymap docs.

The tile grid is drawn for this package from cell positions and uses no survey or map
data; it is MIT licensed, like the package. The true shapes are from Natural Earth
1:10m (public domain).
