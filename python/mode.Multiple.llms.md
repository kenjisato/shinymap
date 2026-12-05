# mode.Multiple

``` python
mode.Multiple(selected=None, max_selection=None, aes=None)
```

Multiple selection mode with customization options.

Use when you need options beyond the simple mode=“multiple” string: - Initial selections - Selection limit (max_selection) - Custom two-state aesthetics

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| selected | list\[str\] \| None | Initially selected region IDs. | `None` |
| max_selection | int \| None | Maximum number of selections allowed. None = unlimited. Once reached, clicks on unselected regions are ignored; clicking a selected region still deselects it. | `None` |
| aes | IndexedAesthetic \| ByGroup \| None | Two-state aesthetic \[unselected, selected\]. Can be aes.Indexed (global) or aes.ByGroup wrapping aes.Indexed. | `None` |

## Examples

``` pycon
>>> from shinymap.mode import Multiple
>>> from shinymap import aes

>>> # Limit to 3 selections
>>> mode = Multiple(max_selection=3)

>>> # Pre-select regions
>>> mode = Multiple(selected=["region_a", "region_b"])

>>> # Custom selection colors with limit
>>> mode = Multiple(
...     max_selection=5,
...     aes=aes.Indexed(
...         fill_color=["gainsboro", "mediumseagreen"],  # gray -> green
...     )
... )
```

## Methods

| Name | Description |
|----|----|
| [to_dict](#shinymap.mode.Multiple.to_dict) | Serialize for JavaScript (snake_case, JS converts to camelCase). |

### to_dict

``` python
mode.Multiple.to_dict()
```

Serialize for JavaScript (snake_case, JS converts to camelCase).
