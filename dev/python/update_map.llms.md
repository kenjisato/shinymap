# update_map

``` python
update_map(id, *, aes=None, value=None, tooltips=None, session=None)
```

Change an input_map’s selection from the server.

`update_map(id, value=...)` sets the selection of an `input_map`, for example to clear it with a button. To change the colors of a map as data changes, use `output_map` with `@render_map`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | The map element ID. | *required* |
| aes | AesType | Not usable yet: it does not update the look (#155). | `None` |
| value | CountMap | Selection state of an `input_map`, as in `input_map(value=)`; `{}` clears it. | `None` |
| tooltips | TooltipMap | Region tooltips. On an `input_map`, pass `value` with it, or the selection goes back to the initial one (#155). | `None` |
| session | Session \| None | A Session instance. If not provided, it is inferred via get_current_session(). | `None` |

## Examples

``` python
from shinymap import update_map

@reactive.effect
@reactive.event(input.clear)
def _():
    update_map("my_map", value={})  # clear the selection

# Select two regions
update_map("my_map", value={"region1": 1, "region2": 1})
```
