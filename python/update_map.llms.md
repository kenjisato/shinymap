# update_map

``` python
update_map(
    id,
    *,
    outline=None,
    aes=None,
    fill_color=None,
    value=None,
    tooltips=None,
    session=None,
)
```

Change an input_map from the server: its regions, its look, its selection.

An input_map’s outline and look, with its tooltips, say what each region is, as an input’s label and choices do. `update_map` changes them, as `ui.update_select(label=, choices=)` does, and sets or keeps the selection. To change an `output_map`, return a new `Map` from its `@render_map`.

Each update that gives `outline`, `aes` or `fill_color` draws the map from its own `input_map(aes=...)` and wash with the update layered over them, as `Map(aes=...)` is over `output_map(aes=...)`. It replaces the look of the previous update: to keep a color, give it again. An update that gives none of them keeps the current look.

A new `outline` stays until the next one, so a later `aes` or `fill_color` names the new regions. It also starts the map’s other labels and selection over:

- Without `tooltips`, the map shows `input_map(tooltips=...)`.
- Without `value`, the selection is the mode’s initial one; the user’s selection named the old regions.
- The map takes the new outline’s viewBox and layers, and lays out its legend again.

Names the map does not have give a warning and are ignored, so a user’s choice never stops the app. To try every outline and look an app can switch among, call `Outline.check` in a test.

The update is sent once the session’s outputs are, so it reaches a map that `@render.ui` builds in the same cycle. Before any `input_map` with this ID exists, `outline`, `aes` and `fill_color` give a warning and are ignored.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| id | str | The map element ID. | *required* |
| outline | Outline \| None | New regions for the map. | `None` |
| aes | AesType | The look, as in `input_map(aes=)`. | `None` |
| fill_color | Mapping\[str, str\] \| None | A color per region ID, as in `Map(fill_color=)`; layered over `aes`. | `None` |
| value | CountMap | Selection state of an `input_map`, as in `input_map(value=)`; `{}` clears it. Without it, the user’s selection stays, unless `outline` is given. | `None` |
| tooltips | TooltipMap | Region tooltips. They replace the map’s tooltips. | `None` |
| session | Session \| None | A Session instance. If not provided, it is inferred via get_current_session(). | `None` |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | `outline`, `aes` or `fill_color` is given for an `output_map`. |
|  | TypeError | `aes` is not an aes object. |

## Examples

``` python
from shinymap import update_map

@reactive.effect
@reactive.event(input.clear)
def _():
    update_map("my_map", value={})  # clear the selection

@reactive.effect
def _():
    # Repaint each region; the user's selection stays
    update_map("my_map", fill_color=colors[input.tone()])

@reactive.effect
def _():
    # Other regions: the selection starts over
    update_map("my_map", outline=outlines[input.which()])
```
