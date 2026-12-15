# API contract: Legend

```python
from shinymap import Legend

Legend(
    colors=None,          # a scale_* result; None = the map's own mode
    *,
    title: str | None = None,
    labels=None,          # see below
    no_data: bool = True, # color scales only
    side: Literal["right", "bottom"] = "right",
)
```

`labels`:

| Source | Type | Meaning |
|---|---|---|
| `scale_continuous`, `scale_sequential`, `scale_diverging` | `Mapping[float, str]` | tick label at each value, replacing the default ticks |
| `scale_qualitative` | `Mapping[str, str]` | display name per category (default: the category) |
| mode (`None`) | `Sequence[str]` | names for the values in order (0, 1, …), e.g. Cycle states |

Accepted by `legend=` on `input_map`, `output_map`, `Map` and `Wash.build` (so `StillLife`).

## Color scales

```python
colors = scale_continuous(values, region_ids, vmin=0, vmax=100)
colors["13"]                      # still a dict: '#…'
Map(fill_color=colors, legend=Legend(colors, title="Rate (%)"))
```

The four `scale_*` functions keep their signatures. Their result is a `dict[str, str]` subclass that also records the scale, for `Legend` only.

## Modes

```python
input_map("plan", outline, Cycle(n=3), aes=look,
          legend=Legend(labels=["never", "want to", "been"]))
```

## Errors (`ValueError`)

- `Legend(colors)` with a dict not made by a `scale_*` function.
- `Legend()` with no source on a map whose mode has no values to show (`Display` without an `aes.Indexed` look).
- `labels` of the wrong type for the source, or a mode label list longer than the values.
- A region ID starting with `_legend` in the outline.
- `side` not `"right"` or `"bottom"`.

## Unchanged

Maps without `legend=` give the same payload as before. Legend regions never appear in input values, `main_regions()`, or tooltips.
