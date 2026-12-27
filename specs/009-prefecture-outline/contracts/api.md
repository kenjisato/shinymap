# Contract: `shinymapjp.prefectures`

```python
def prefectures() -> shinymap.outline.Outline
```

- Returns a new `Outline` on each call (callers may transform it).
- Equal to `shinymap.outline.load_sample("japan")`: regions `"01"`–`"47"` (JIS X 0401),
  the `_inset_frames` overlay around Okinawa, `metadata["names"]` (`en`, `ja`), and the
  sample's `source`, `source_url`, `license` and `id_scheme`.
- No labels.

Not promised: shapes or coordinates beyond "the same as the `japan` sample"; if shinymap
updates the sample, this map changes with it.
