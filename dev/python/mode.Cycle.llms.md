# mode.Cycle

``` python
mode.Cycle(n, values=None, aes=None)
```

Cycle mode - finite state cycling (e.g., traffic light survey).

Each click cycles through n states: 0 -\> 1 -\> 2 -\> … -\> n-1 -\> 0. Use with aes.Indexed to define visual appearance for each state.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| n | int | Number of states (e.g., 4 for unrated-\>bad-\>okay-\>good-\>unrated). | *required* |
| values | dict\[str, int\] \| None | Initial state per region {id: state_index}. Default: all 0. | `None` |
| aes | IndexedAesthetic \| ByGroup \| None | Indexed aesthetic with styles for each state. Can be aes.Indexed (global) or aes.ByGroup wrapping aes.Indexed. Index is computed as: count % n (wrapping). | `None` |

## Examples

``` pycon
>>> from shinymap.mode import Cycle
>>> from shinymap import aes
>>> from shinymap.aes.color import HUE_CYCLE_4

>>> # Rating survey: unrated, bad, okay, good (4 states)
>>> mode = Cycle(
...     n=4,
...     aes=aes.Indexed(fill_color=HUE_CYCLE_4),
... )

>>> # Per-group palettes (color coordination quiz)
>>> mode = Cycle(
...     n=2,
...     aes=aes.ByGroup(
...         question_1=aes.Indexed(fill_color=["lightblue", "royalblue"]),
...         question_2=aes.Indexed(fill_color=["palegreen", "forestgreen"]),
...     ),
... )
```

## Methods

| Name | Description |
|----|----|
| [to_dict](#shinymap.mode.Cycle.to_dict) | Serialize for JavaScript (snake_case, JS converts to camelCase). |

### to_dict

``` python
mode.Cycle.to_dict()
```

Serialize for JavaScript (snake_case, JS converts to camelCase).
