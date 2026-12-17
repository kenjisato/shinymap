# API contract: Legend

Revised 2026-12-16 (#124, latest decision): `Legend` takes no colors argument.

```python
from shinymap import Legend

Legend(
    *,
    title: str | None = None,
    labels=None,          # see below
    no_data: bool = True, # color scales only
    side: Literal["right", "bottom"] = "right",
)
```

`Legend()` shows what the map is colored with: the scale of the `scale_*` colors given to `fill_color=`, when there are any; otherwise the looks of the map's mode.

`labels`:

| Source | Type | Meaning |
|---|---|---|
| `scale_continuous`, `scale_sequential`, `scale_diverging` | `Mapping[float, str]` | tick label at each value, replacing the default ticks |
| `scale_qualitative` | `Mapping[str, str]` | display name per category (default: the category) |
| mode | `Sequence[str]` | names for the values in order (0, 1, …), e.g. Cycle states |

Accepted by `legend=` on `input_map`, `output_map`, `Map` and `Wash.build` (so `StillLife`).

## Color scales

```python
output_map("rate", outline, legend=Legend(title="Rate (%)"))

@render_map
def rate():
    colors = scale_continuous(values(), region_ids, vmin=0, vmax=100)
    return Map(fill_color=colors)  # the legend follows each redraw
```

The four `scale_*` functions keep their signatures. Their result is a `dict[str, str]` subclass that also records the scale. `Map(fill_color=...)` / `MapBuilder.with_fill_color()` keep that scale, and the legend is built from it at each draw. `Map(legend=...)` replaces the `output_map`'s legend.

## Modes

```python
input_map("plan", outline, Cycle(n=3, aes=aes.Indexed(fill_color=[...])),
          legend=Legend(labels=["never", "want to", "been"]))
```

## Errors (`ValueError`)

- A legend on a map whose `fill_color=` layers colors from two different `scale_*` calls: the legend cannot tell which scale to show. Without `legend=`, such a map draws as before (no error, no warning); the same scale twice, the same `scale_*` call given in parts, or a plain dict over it, is fine either way.
- `Legend()` on a map with neither a scale in `fill_color=` nor a mode with looks to show: "color the map with a `scale_*` function or give the mode an `aes.Indexed`".
- `labels` of the wrong type for the source, or a mode label list longer than the values.
- `side` not `"right"` or `"bottom"`.

## Unchanged

Maps without `legend=` give the same payload as before. Legend regions never appear in input values, `main_regions()`, or tooltips. If an outline region ID already starts with `_legend`, the legend's IDs take one more `_` in front (`__legend…`, `___legend…`) until none does, so they never collide with the author's regions and the legend never raises for an ID.
