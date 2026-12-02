# aes.color.scale_qualitative

``` python
aes.color.scale_qualitative(
    categories,
    region_ids,
    palette=QUALITATIVE,
    neutral_color=NEUTRALS['fill'],
)
```

Create a qualitative color scale for categorical data.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| categories | Mapping\[str, str \| None\] | Mapping of region_id to category name (or None) | *required* |
| region_ids | list\[str\] | All region IDs to include | *required* |
| palette | list\[str\] | Color palette to use (cycles if more categories than colors) | `QUALITATIVE` |
| neutral_color | str | Color for regions with no category | `NEUTRALS['fill']` |

## Returns

| Name | Type             | Description                       |
|------|------------------|-----------------------------------|
|      | dict\[str, str\] | Mapping of region_id to hex color |
