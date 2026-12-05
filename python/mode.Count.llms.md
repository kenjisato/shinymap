# mode.Count

``` python
mode.Count(values=None, max_count=None, aes=None)
```

Count mode - unbounded counting.

Each click increments the count. Use with aes.Indexed to define visual appearance based on count (with clamping for index lookup).

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| values | dict\[str, int\] \| None | Initial counts per region {id: count}. Default: all 0. | `None` |
| max_count | int \| None | Optional cap for aesthetic indexing (clamping). If None, uses len(aes list) - 1 as the cap. | `None` |
| aes | IndexedAesthetic \| ByGroup \| None | Indexed aesthetic for visual feedback. Can be aes.Indexed (global) or aes.ByGroup wrapping aes.Indexed. Index is computed as: min(count, len(list) - 1) (clamping). | `None` |

## Examples

``` pycon
>>> from shinymap.mode import Count
>>> from shinymap import aes
>>> from shinymap.utils import linspace

>>> # Heat map with opacity gradient
>>> mode = Count(
...     aes=aes.Indexed(
...         fill_color="darkorange",
...         fill_opacity=linspace(0.0, 1.0, num=6),
...     ),
... )

>>> # Per-group palettes
>>> mode = Count(
...     aes=aes.ByGroup(
...         group_a=aes.Indexed(
...             fill_color="crimson", fill_opacity=linspace(0.2, 1.0, num=5)
...         ),
...         group_b=aes.Indexed(
...             fill_color="royalblue", fill_opacity=linspace(0.2, 1.0, num=5)
...         ),
...     ),
... )
```

## Methods

| Name | Description |
|----|----|
| [to_dict](#shinymap.mode.Count.to_dict) | Serialize for JavaScript (snake_case, JS converts to camelCase). |

### to_dict

``` python
mode.Count.to_dict()
```

Serialize for JavaScript (snake_case, JS converts to camelCase).
