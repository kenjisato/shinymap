# mode.Single

``` python
mode.Single(selected=None, allow_deselect=True, aes=None)
```

Single selection mode with customization options.

Use when you need options beyond the simple mode=“single” string: - Initial selection - Disable deselection - Custom two-state aesthetics

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| selected | str \| None | Initially selected region ID. | `None` |
| allow_deselect | bool | If True (default), clicking selected region deselects it. | `True` |
| aes | IndexedAesthetic \| ByGroup \| None | Two-state aesthetic \[unselected, selected\]. Can be aes.Indexed (global) or aes.ByGroup wrapping aes.Indexed. | `None` |

## Examples

``` pycon
>>> from shinymap.mode import Single
>>> from shinymap import aes

>>> # Pre-select a region
>>> mode = Single(selected="region_a")

>>> # Disable deselection (must always have one selected)
>>> mode = Single(allow_deselect=False)

>>> # Custom selection colors
>>> mode = Single(
...     aes=aes.Indexed(
...         fill_color=["gainsboro", "royalblue"],  # gray -> blue
...     )
... )
```

## Methods

| Name | Description |
|----|----|
| [to_dict](#shinymap.mode.Single.to_dict) | Serialize for JavaScript (snake_case, JS converts to camelCase). |

### to_dict

``` python
mode.Single.to_dict()
```

Serialize for JavaScript (snake_case, JS converts to camelCase).
