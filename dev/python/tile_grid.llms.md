# tile_grid

``` python
tile_grid(shape='square', *, labels='ja')
```

Japan’s 47 prefectures as a tile grid: one equal cell per prefecture.

Cells sit roughly where the prefectures are, and Hokkaido, Honshu, Shikoku, Kyushu and Okinawa are kept apart by empty cells, like the sea on a map. Every prefecture gets the same area, so small ones (Tokyo, Kagawa) are as visible and as easy to click as large ones.

Region IDs are JIS X 0401 codes (`"01"` to `"47"`), the same as shinymap’s `japan` sample map, so data keyed by code works on both. `outline.metadata["names"]` maps each ID to its name in `"en"` and `"ja"`, as in the sample map.

The layout is drawn for shinymapjp from cell positions and uses no survey data; it is MIT licensed.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| shape | Shape | `"square"` (default) or `"hex"`: pointy-top hexagons, the same positions as the squares with every other row shifted half a cell. | `'square'` |
| labels | Labels \| None | Text in each cell: `"ja"` (default) for short Japanese names (`東京`, `北海道`), `"en"` for English names (`Tokyo`, `Hyōgo`), or `None` for no labels. Labels are in the annotation layer, so a click on a label selects its cell. | `'ja'` |

## Returns

| Name | Type    | Description                 |
|------|---------|-----------------------------|
|      | Outline | A new Outline on each call. |

## Raises

| Name | Type       | Description                                            |
|------|------------|--------------------------------------------------------|
|      | ValueError | If `shape` or `labels` is not one of the values above. |

## Examples

``` pycon
>>> from shinymapjp import tile_grid
>>> outline = tile_grid()
>>> outline.metadata["names"]["ja"]["13"]
'東京都'
>>> outline.regions["_label_13"][0].text
'東京'
```
