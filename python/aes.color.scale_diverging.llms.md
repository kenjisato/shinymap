# aes.color.scale_diverging

``` python
aes.color.scale_diverging(
    values,
    region_ids,
    low_color='#ef4444',
    mid_color='#f3f4f6',
    high_color='#3b82f6',
    midpoint=0.0,
)
```

Create a diverging color scale (red-white-blue style).

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| values | Mapping\[str, float\] | Mapping of region_id to numeric value | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| low_color | str | Color for low values | `'#ef4444'` |
| mid_color | str | Color for midpoint value | `'#f3f4f6'` |
| high_color | str | Color for high values | `'#3b82f6'` |
| midpoint | float | Value that maps to mid_color | `0.0` |

## Returns

| Name | Type             | Description                       |
|------|------------------|-----------------------------------|
|      | dict\[str, str\] | Mapping of region_id to hex color |
