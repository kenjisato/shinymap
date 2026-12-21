# StillLife

``` python
StillLife(builder, *, value=None, hovered=None, map_id=None, wash=None)
```

Static snapshot of a map for aesthetic analysis and SVG export.

Like a still life painting, this class captures a map’s state at a specific moment, allowing you to:

- Inspect resolved aesthetics for any region
- Export a static SVG with specific hover/selection states

It takes what `@render_map` returns, `Map(...)`, to draw the map as the browser shows it, or a builder from a wash’s `build()`, such as `default_wash.build()`.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| builder | MapBuilder | `Map(...)`, or a MapBuilder from `WashResult.build()`. | *required* |
| value | dict\[str, int\] \| None | Override value dict. If None, uses builder’s value. | `None` |
| hovered | str \| None | Region ID to show as hovered. | `None` |
| map_id | str \| None | ID of an `output_map()`. The picture then uses that output’s outline, mode, wash and `aes`, with the map layered over them exactly as `@render_map` does, so `Map()` needs no outline. In a session it uses the `output_map()` that this session shows, as `@render_map` does; outside a session, the latest one created. | `None` |
| wash | WashResult \| None | Wash to draw a `Map(...)` with, when there is no `output_map()` to follow. Default: `shinymap.default_wash`. | `None` |

## Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | If both `map_id` and `wash` are given, if `map_id` names no `output_map()`, if there is no outline, or if a builder from a wash’s `build()` is combined with either. |

## Examples

``` python
>>> from shinymap import Wash, StillLife, aes, Outline
>>> wc = Wash(shape=aes.ByState(
...     base=aes.Shape(fill_color="gainsboro"),
...     select=aes.Shape(fill_color="royalblue"),
... ))
>>> outline = Outline.from_dict({"a": "M 0 0 L 10 10", "b": "M 20 0 L 30 10"})
>>> builder = wc.build(outline, value={"a": 1, "b": 0})
>>> pic = StillLife(builder)
>>> pic.aes("a")["fill_color"]  # Selected (value=1)
'royalblue'
>>> pic.aes("b")["fill_color"]  # Not selected (value=0)
'gainsboro'
```

Pass `Map(...)` to draw it with the default wash, or follow an `output_map()` with `map_id=`:

``` python
>>> from shinymap import Map, output_map
>>> outline = Outline.from_dict({"a": "M 0 0 L 10 0 L 10 10 Z"})
>>> pic = StillLife(Map(outline, fill_color={"a": "red"}))
>>> pic.aes("a")["fill_color"]
'red'
>>> _ = output_map("result", outline)
>>> pic = StillLife(Map(fill_color={"a": "lime"}), map_id="result")
>>> pic.aes("a")["fill_color"]
'lime'
```

## Methods

| Name | Description |
|----|----|
| [aes](#shinymap.StillLife.aes) | Get resolved aesthetic for a region. |
| [aes_table](#shinymap.StillLife.aes_table) | Get resolved aesthetics for multiple regions. |
| [to_svg](#shinymap.StillLife.to_svg) | Generate static SVG with resolved aesthetics. |

### aes

``` python
StillLife.aes(region, *, is_hovered=None)
```

Get resolved aesthetic for a region.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| region | str | Region ID to get aesthetic for | *required* |
| is_hovered | bool \| None | Override hover state. If None, uses the hovered region set in StillLife constructor. | `None` |

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, Any\] | Dict of resolved aesthetic properties (fill_color, stroke_width, etc.) |

#### Examples

``` python
>>> from shinymap import Wash, StillLife, aes, Outline
>>> wc = Wash(shape=aes.ByState(
...     base=aes.Shape(fill_color="gainsboro", stroke_width=1.0),
...     select=aes.Shape(fill_color="royalblue"),
... ))
>>> outline = Outline.from_dict({"a": "M 0 0 L 10 10"})
>>> builder = wc.build(outline, value={"a": 1})
>>> pic = StillLife(builder)
>>> resolved = pic.aes("a")
>>> resolved["fill_color"]
'royalblue'
>>> resolved["stroke_width"]
1.0
```

### aes_table

``` python
StillLife.aes_table(region_ids=None)
```

Get resolved aesthetics for multiple regions.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| region_ids | list\[str\] \| None | Specific region IDs to include. If None, includes all regions in the outline. | `None` |

#### Returns

| Name | Type | Description |
|----|----|----|
|  | list\[dict\[str, Any\]\] | List of dicts, each containing region_id and resolved aesthetics. |

#### Examples

``` python
>>> from shinymap import Wash, StillLife, aes, Outline
>>> wc = Wash(shape=aes.Shape(fill_color="gainsboro"))
>>> outline = Outline.from_dict({"a": "M 0 0", "b": "M 10 0"})
>>> builder = wc.build(outline, value={"a": 1, "b": 0})
>>> pic = StillLife(builder)
>>> table = pic.aes_table()
>>> len(table)
2
>>> table[0]["region_id"] in ["a", "b"]
True
```

### to_svg

``` python
StillLife.to_svg(output=None, *, fit=False)
```

Generate static SVG with resolved aesthetics.

Renders layers in order: underlay → base → overlay → selection → hover → annotation. Regions with an indexed aesthetic show their state in the base layer and get no selection copy, as in the JS components.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| output | str \| Path \| None | If provided, write SVG to file and return None. If None, return SVG as string. | `None` |
| fit | bool | If True, the SVG fills its container (`width="100%"`, `height="100%"`) and keeps its aspect ratio, e.g. inside `ui.HTML()` or a page. If False, its size is the viewBox’s, in pixels. | `False` |

#### Returns

| Name | Type        | Description                                   |
|------|-------------|-----------------------------------------------|
|      | str \| None | SVG string if output is None, otherwise None. |
