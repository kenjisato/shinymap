# aes.color.scale_sequential

``` python
aes.color.scale_sequential(
    counts,
    region_ids,
    palette=SEQUENTIAL_BLUE,
    neutral_color=NEUTRALS['fill'],
    max_count=None,
)
```

Create a sequential color scale based on counts.

Regions with count=0 get the neutral color. Regions with counts are colored from palette\[0\] (low) to palette\[-1\] (high).

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| counts | Mapping\[str, int\] | Mapping of region_id to count | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| palette | list\[str\] | Color palette to use (default: `shinymap.aes.color.SEQUENTIAL_BLUE`) | `SEQUENTIAL_BLUE` |
| neutral_color | str | Color for regions with count=0 | `NEUTRALS['fill']` |
| max_count | int \| None | Fixed maximum for scaling. If None, uses dynamic max from counts. For interactive visualizations, use a fixed value to prevent other regions from changing color when one region is clicked. | `None` |

## Returns

| Name | Type             | Description                       |
|------|------------------|-----------------------------------|
|      | dict\[str, str\] | Mapping of region_id to hex color |
