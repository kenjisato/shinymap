# StillLife

``` python
StillLife(builder, *, value=None, hovered=None, map_id=None, wash=None)
```

Static snapshot of a map for aesthetic analysis and SVG export.

Like a still life painting, this class captures a map’s state at a specific moment, allowing you to:

- Inspect resolved aesthetics for any region
- Export a static SVG with specific hover/selection states

It takes what `@render_map` returns, `Map(...)`, or a builder from a wash’s `build()`, such as `default_wash.build()` (see `__init__`).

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
