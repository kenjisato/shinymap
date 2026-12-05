# mode.Display

``` python
mode.Display(aes=None, clickable=False, input_id=None)
```

Display-only mode for output_map.

Regions respond to hover but not click by default. Value determines which indexed aesthetic to use, enabling declarative value-to-color mapping.

This mode is specifically for output_map, allowing you to prepopulate the color scale in the UI declaration rather than computing it in the render function.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| aes | IndexedAesthetic \| ByGroup \| None | Indexed aesthetic mapping values to colors. Can be aes.Indexed (global) or aes.ByGroup wrapping aes.Indexed. Index is computed as: min(value, len(list) - 1) (clamping). | `None` |
| clickable | bool | If True, clicking a region emits an input event with the region ID. Use with @reactive.event to trigger actions like showing modals. Default is False. | `False` |
| input_id | str \| None | Custom input ID for click events. If None (default), uses “{output_map_id}\_click”. Only used when clickable=True. | `None` |

Example:: from shinymap.mode import Display from shinymap import aes, output_map, render_map, Outline

    outline = Outline.from_dict({
        "question_1": "M 5 5 L 5 10 L 10 10 L 10 5 Z",
        "question_2": "M 7 7 L 7 9 L 9 9 L 9 7 Z"
    })

    # Traffic light colors for status values
    _ = output_map(
        "status_map",
        outline,
        mode=Display(aes=aes.Indexed(
            fill_color=["whitesmoke", "mediumseagreen", "orange", "crimson"]
        ))
    )

    @render_map
    def status_map():
        # value 0=unknown, 1=good, 2=warning, 3=error
        return Map(outline, value=status_values)

    # Clickable display map for triggering actions
    _ = output_map(
        "clickable_map",
        outline,
        mode=Display(clickable=True)
    )

    @reactive.effect
    @reactive.event(input.clickable_map_click)
    def show_region_modal():
        region_id = input.clickable_map_click()
        # Show modal with region details

    # Custom input ID
    _ = output_map(
        "my_map",
        outline,
        mode=Display(clickable=True, input_id="region_clicked")
    )

## Methods

| Name | Description |
|----|----|
| [get_click_input_id](#shinymap.mode.Display.get_click_input_id) | Get the click input ID for this mode. |
| [to_dict](#shinymap.mode.Display.to_dict) | Serialize for JavaScript (snake_case, JS converts to camelCase). |

### get_click_input_id

``` python
mode.Display.get_click_input_id(output_id)
```

Get the click input ID for this mode.

#### Parameters

| Name      | Type | Description         | Default    |
|-----------|------|---------------------|------------|
| output_id | str  | The output map’s ID | *required* |

#### Returns

| Name | Type        | Description                                             |
|------|-------------|---------------------------------------------------------|
|      | str \| None | The input ID for click events, or None if not clickable |

### to_dict

``` python
mode.Display.to_dict()
```

Serialize for JavaScript (snake_case, JS converts to camelCase).
