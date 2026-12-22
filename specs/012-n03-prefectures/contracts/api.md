# API contract: `prefectures()`

```python
prefectures(
    pref: str | Sequence[str] | None = None,
    *,
    source: Literal["natural_earth", "n03"] = "natural_earth",
    distant_islands: Literal["inset", "in_place", "omit"] | None = None,
) -> Outline
```

## `source="natural_earth"` (default)

Unchanged: `load_sample("japan")`. Giving `pref` or `distant_islands` raises `ValueError` that names `source="n03"`.

Since #265, `source` defaults to `None`: left out, it is `"n03"` when `pref` or `distant_islands` is given and `"natural_earth"` otherwise. The `ValueError` above is for an explicit `source="natural_earth"`.

## `source="n03"`

- `pref`: a code `"01"`–`"47"` or a list of them; `None` means all 47. Errors as `municipalities()`.
- `distant_islands`: as `municipalities()`; `None` means `"inset"`.
- Regions: one per prefecture, ID = code. An island group is part of its prefecture's region.
- Coordinates and view box: equal to `municipalities(pref, distant_islands=...)` for the same arguments.
- Overlay `_inset_frames` when groups are moved, the same frames as the municipality map.
- Metadata: `names` (`"ja"`, `"en"`), and the municipality maps' `source`, `source_url`, `edition`, `license`, `credit`, `generated_by`; `id_scheme` says JIS X 0401; `island_groups` when relevant.
- A new Outline on each call.
