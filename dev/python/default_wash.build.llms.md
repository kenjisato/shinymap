# default_wash.build

``` python
default_wash.build(
    outline,
    *,
    mode=None,
    aes=MISSING,
    value=None,
    tooltips=None,
    view_box=None,
    layers=None,
    legend=None,
)
```

Create a MapBuilder with wash aesthetics applied.

This is the entry point for static analysis via StillLife: - Create a MapBuilder with resolved aesthetics - Pass to StillLife for aesthetic inspection - Use StillLife.to_svg() for static SVG export

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| outline | Outline | Outline object with regions and metadata | *required* |
| mode | ModeType \| Display \| None | Mode the picture represents (e.g. `Cycle(n=4, aes=aes.Indexed(...))`). Needed for indexed aesthetics; selection-only pictures can omit it. | `None` |
| aes | AesParam | Aesthetic overrides (merged with wash defaults) | `MISSING` |
| value | dict\[str, int\] \| None | Region values (determines selection state, or the index for indexed aesthetics) | `None` |
| tooltips | dict\[str, str\] \| None | Region tooltips | `None` |
| view_box | tuple\[float, float, float, float\] \| None | Override viewBox tuple | `None` |
| layers | dict\[str, list\[str\]\] \| None | Layer configuration | `None` |
| legend | Legend \| None | A `Legend` drawn beside the map | `None` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | 'MapBuilder' | MapBuilder with \_outline and \_resolved_aes populated for StillLife |

## Examples

``` python
>>> from shinymap import Wash, StillLife, aes, Outline
>>> wc = Wash(shape=aes.Shape(fill_color="gainsboro"))
>>> outline = Outline.from_dict({"a": "M 0 0 L 10 10"})
>>> builder = wc.build(outline, value={"a": 1})
>>> pic = StillLife(builder)
>>> pic.aes("a")["fill_color"]
'gainsboro'
```
