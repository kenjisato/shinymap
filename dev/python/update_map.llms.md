# update_map

``` python
update_map(id, *, aes=None, value=None, tooltips=None, session=None)
```

Update an input_map or output_map without full re-render.

For input_map: Updates aesthetics and selection state. For output_map: Updates aesthetics only (use @render_map for data changes).

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | The map element ID | *required* |
| aes | AesType | Aesthetic configuration (ByGroup, ByState, or BaseAesthetic) | `None` |
| value | CountMap | (input_map only) Selection state; pass {} to clear all selections | `None` |
| tooltips | TooltipMap | Region tooltips | `None` |
| session | Session \| None | A Session instance. If not provided, it is inferred via get_current_session() | `None` |

## Examples

``` pycon
from shinymap import aes
from shinymap.ui import update_map

# Update aesthetics with ByGroup (per-region colors)
update_map("my_map", aes=aes.ByGroup(
    region1=aes.Shape(fill_color="#ff0000"),
    region2=aes.Shape(fill_color="#00ff00"),
))

# Update with ByState (base/select/hover)
update_map("my_map", aes=aes.ByState(
    base=aes.Shape(fill_color="#e2e8f0"),
    select=aes.Shape(fill_color="#bfdbfe"),
))

# Clear all selections (input_map only)
update_map("my_map", value={})

# Set specific selections (input_map only)
update_map("my_map", value={"region1": 1, "region2": 1})
```

Note: - Uses shallow merge semantics: new properties override existing ones - Properties not specified are left unchanged - For output_map data updates, use @render_map re-execution instead
