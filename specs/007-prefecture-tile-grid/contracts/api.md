# Contract: `shinymapjp.tile_grid`

```python
def tile_grid(
    shape: Literal["square", "hex"] = "square",
    *,
    labels: Literal["ja", "en"] | None = "ja",
) -> shinymap.outline.Outline
```

- Returns a new `Outline` on each call (callers may transform it).
- Regions: `"01"`–`"47"` (JIS X 0401), one cell each, equal size. Positions: layout A
  (square) / H (hex) on #178.
- Labels: `text` elements `_label_<code>` in the `annotation` layer; `"ja"` short names
  (`東京`, `北海道`), `"en"` English names as in the `japan` sample, macrons kept (`Tokyo`, `Hyōgo`, `Ōita`), `None` none.
- `metadata`: `viewBox`, `names` (`en`, `ja`; same values as `load_sample("japan")`),
  `source`, `license` (`"MIT"`), `id_scheme` (`"JIS X 0401"`), `shape`.
- Raises `ValueError` naming the valid values for an unknown `shape` (`"square"`, `"hex"`) or `labels` (`"ja"`, `"en"`, `None`).

Not promised: exact coordinates, cell size or viewBox numbers (only equal cells and the
approved positions).
