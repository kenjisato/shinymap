# aes.color.scale_sequential

``` python
aes.color.scale_sequential(
    counts,
    region_ids,
    palette=SEQUENTIAL_BLUE,
    max_count=None,
)
```

Color counts (clicks, tallies) along a sequential palette.

Count 0 is `palette[0]` and `max_count` is `palette[-1]`. A region missing from `counts` counts as 0 (as `value_counts()` leaves out zeros), so every region gets a palette color and there is no “no data” color. For data that can be unknown, use `scale_continuous`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| counts | Mapping\[str, int\] | Mapping of region_id to count | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| palette | list\[str\] | Color palette to use (default: `shinymap.aes.color.SEQUENTIAL_BLUE`) | `SEQUENTIAL_BLUE` |
| max_count | int \| None | Fixed maximum for scaling. If None, uses dynamic max from counts. For interactive visualizations, use a fixed value to prevent other regions from changing color when one region is clicked. | `None` |

## Returns

| Name | Type             | Description                       |
|------|------------------|-----------------------------------|
|      | dict\[str, str\] | Mapping of region_id to hex color |
