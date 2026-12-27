# Outline

``` python
Outline(regions, metadata=dict())
```

Canonical outline representation with polymorphic elements.

This class encapsulates SVG outline with metadata. It supports both: - v0.x format: String-based paths (for backward compatibility) - v1.x format: Polymorphic element objects (Circle, Rect, Path, etc.)

The class automatically converts between formats for seamless migration.

## Attributes

| Name | Type | Description |
|----|----|----|
| regions | Regions | Regions object (dict subclass) mapping region IDs to lists of elements (str for v0.x compatibility, Element objects for v1.x) |
| metadata | dict\[str, Any\] | Optional metadata dict (viewBox, overlays, source, license, etc.) |

## Note on aesthetics

SVG elements preserve aesthetic attributes (fill, stroke, etc.) but these are NOT used by shinymap for rendering. Interactive appearance is controlled via Python API. Preserved values are for SVG export and reference only.

## Examples

``` pycon
>>> # v0.x format (backward compatible)
>>> data = {"region1": ["M 0 0 L 10 0"], "_metadata": {"viewBox": "0 0 100 100"}}
>>> geo = Outline.from_dict(data)

>>> # v1.x format (polymorphic elements)
>>> from shinymap.svg import Circle
>>> geo = Outline(regions={"r1": [Circle(cx=100, cy=100, r=50)]}, metadata={})
```

## Methods

| Name | Description |
|----|----|
| [annotation_ids](#shinymap.Outline.annotation_ids) | Get region IDs in the annotation layer. |
| [check](#shinymap.Outline.check) | Check that what names regions fits this outline; raise if it does not. |
| [from_dict](#shinymap.Outline.from_dict) | Load outline from dict (supports v0.x strings and v1.x element dicts). |
| [from_json](#shinymap.Outline.from_json) | Load outline from JSON file. |
| [from_svg](#shinymap.Outline.from_svg) | Extract outline from SVG file (all element types). |
| [groups](#shinymap.Outline.groups) | Get group membership from metadata. |
| [hidden_ids](#shinymap.Outline.hidden_ids) | Get region IDs in the hidden layer. |
| [layers_dict](#shinymap.Outline.layers_dict) | Get layers configuration dict for JavaScript props. |
| [main_regions](#shinymap.Outline.main_regions) | Get main regions (excluding overlay layer). |
| [merge_layers](#shinymap.Outline.merge_layers) | Merge provided layers with outline’s metadata. |
| [metadata_dict](#shinymap.Outline.metadata_dict) | Build outline metadata dict for JavaScript props. |
| [move_group](#shinymap.Outline.move_group) | Rename a region or merge multiple regions into a group (returns new Outline). |
| [move_layer](#shinymap.Outline.move_layer) | Move regions to the specified layer (returns new Outline object). |
| [overlay_ids](#shinymap.Outline.overlay_ids) | Get region IDs in the overlay layer. |
| [overlay_regions](#shinymap.Outline.overlay_regions) | Get overlay regions only. |
| [path_as_line](#shinymap.Outline.path_as_line) | Mark regions as lines described in path notation. |
| [region_types](#shinymap.Outline.region_types) | Get aesthetic element type for each region. |
| [relabel](#shinymap.Outline.relabel) | Rename or merge regions (returns new Outline object). |
| [set_overlays](#shinymap.Outline.set_overlays) | Set overlay region IDs in metadata (returns new Outline object). |
| [to_dict](#shinymap.Outline.to_dict) | Export to dict in shinymap JSON format. |
| [to_json](#shinymap.Outline.to_json) | Write outline to JSON file. |
| [underlay_ids](#shinymap.Outline.underlay_ids) | Get region IDs in the underlay layer. |
| [update_metadata](#shinymap.Outline.update_metadata) | Update metadata (returns new Outline object). |
| [viewbox](#shinymap.Outline.viewbox) | Get viewBox from metadata, or compute from outline coordinates. |

### annotation_ids

``` python
Outline.annotation_ids()
```

Get region IDs in the annotation layer.

The annotation layer renders above hover/selection layers, ensuring text labels and other annotations are always visible.

#### Returns

| Name | Type        | Description                                |
|------|-------------|--------------------------------------------|
|      | list\[str\] | List of region IDs in the annotation layer |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_label": [{"type": "text", "x": 50, "y": 50, "text": "A"}],
...     "_metadata": {"annotation": ["_label"]}
... })
>>> geo.annotation_ids()
['_label']
```

### check

``` python
Outline.check(aes=None, fill_color=None, tooltips=None, value=None, mode=None)
```

Check that what names regions fits this outline; raise if it does not.

`input_map()` checks these names when the app starts. An app that switches among outlines and looks with `update_map(outline=, aes=)` meets each pair only when a user picks it, and there a name that does not fit is ignored with a warning. Call `check` in a test, or when the app starts, to try every pair ahead.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| aes | Any | An aes, as `input_map(aes=)` takes; its `ByGroup` keys must be regions or groups of the outline. | `None` |
| fill_color | Mapping\[str, Any\] \| None | A color per region ID. | `None` |
| tooltips | Mapping\[str, Any\] \| None | A tooltip per region ID. | `None` |
| value | Mapping\[str, Any\] \| None | A count per region ID, as `input_map(value=)` takes. | `None` |
| mode | Any | A mode; its `selected` regions and the keys of its `aes` are checked. | `None` |

#### Raises

| Name | Type | Description |
|----|----|----|
|  | ValueError | A name is not a region (or group) of the outline. The message lists every argument that does not fit. |

#### Examples

``` pycon
>>> from shinymap import Outline, aes
>>> a, b = "M 0 0 L 1 0 L 1 1 Z", "M 2 0 L 3 0 L 3 1 Z"
>>> outlines = {
...     "ab": Outline.from_dict({"a": a, "b": b}),
...     "a": Outline.from_dict({"a": a}),
... }
>>> looks = {"plain": aes.Shape(fill_color="white"),
...          "b gold": aes.ByGroup(b=aes.Shape(fill_color="gold"))}
>>> outlines["ab"].check(aes=looks["b gold"])
>>> outlines["a"].check(aes=looks["b gold"])
Traceback (most recent call last):
...
ValueError: outline.check(): aes= names a region or group that is not in ...
```

In a test, try every pair:

``` python
@pytest.mark.parametrize("outline", outlines.values())
@pytest.mark.parametrize("look", looks.values())
def test_pair_fits(outline, look):
    outline.check(aes=look)
```

### from_dict

``` python
Outline.from_dict(data)
```

Load outline from dict (supports v0.x strings and v1.x element dicts).

Automatically detects format and converts: - v0.x: String paths → kept as strings (backward compatible) - v1.x: Element dicts → deserialized to Element objects

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| data | dict\[str, Any\] | Dictionary with regions and optional \_metadata key | *required* |

#### Returns

| Name | Type    | Description                                       |
|------|---------|---------------------------------------------------|
|      | Outline | Outline object with normalized list-based regions |

#### Raises

| Name | Type       | Description                            |
|------|------------|----------------------------------------|
|      | ValueError | If \_metadata exists but is not a dict |

#### Examples

``` pycon
>>> # v0.x string format (backward compatible)
>>> outline = Outline.from_dict({"a": "M 0 0 L 10 0"})
>>> list(outline.regions.keys())
['a']

>>> # v0.x list format
>>> outline = Outline.from_dict({"a": ["M 0 0", "L 10 0"]})
>>> outline.regions["a"]
['M 0 0', 'L 10 0']

>>> # v1.x element format
>>> data = {"a": [{"type": "circle", "cx": 100, "cy": 100, "r": 50}]}
>>> outline = Outline.from_dict(data)
>>> outline.regions["a"]
[Circle(cx=100, cy=100, r=50)]
```

### from_json

``` python
Outline.from_json(json_path)
```

Load outline from JSON file.

#### Parameters

| Name      | Type            | Description                          | Default    |
|-----------|-----------------|--------------------------------------|------------|
| json_path | str \| PathType | Path to JSON file in shinymap format | *required* |

#### Returns

| Name | Type    | Description                                     |
|------|---------|-------------------------------------------------|
|      | Outline | Outline object with normalized list-based paths |

#### Examples

``` pycon
>>> geo = Outline.from_json("my_map.json")  # doctest: +SKIP
>>> geo.regions.keys()  # doctest: +SKIP
dict_keys(['01', '02', ...])
```

### from_svg

``` python
Outline.from_svg(svg_path, extract_viewbox=True)
```

Extract outline from SVG file (all element types).

Extracts all supported SVG shape elements (path, circle, rect, polygon, ellipse, line, text) and generates auto-IDs for elements without IDs. This is v1.0 behavior - returns polymorphic Element objects instead of path strings.

Preserves SVG aesthetics (fill, stroke, etc.) but these are NOT used by shinymap for rendering. See class docstring for details.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| svg_path | str \| PathType | Path to input SVG file | *required* |
| extract_viewbox | bool | If True, extract viewBox from SVG root element | `True` |

#### Returns

| Name | Type    | Description                                          |
|------|---------|------------------------------------------------------|
|      | Outline | Outline object with extracted elements (v1.x format) |

#### Raises

| Name | Type              | Description                                         |
|------|-------------------|-----------------------------------------------------|
|      | FileNotFoundError | If svg_path does not exist                          |
|      | ValueError        | If SVG parsing fails, or two elements share an `id` |

#### Examples

``` pycon
>>> # Basic extraction (all element types)
>>> geo = Outline.from_svg("design.svg")  # doctest: +SKIP
>>> geo.regions.keys()  # doctest: +SKIP
dict_keys(['circle_1', 'rect_1', 'path_1', 'text_1'])

>>> # With transformations
>>> geo = Outline.from_svg("map.svg")  # doctest: +SKIP
>>> geo.relabel({"hokkaido": ["circle_1", "circle_2"]})  # doctest: +SKIP
>>> geo.set_overlays(["_border"])  # doctest: +SKIP
>>> geo.to_json("output.json")  # doctest: +SKIP
```

### groups

``` python
Outline.groups()
```

Get group membership from metadata.

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, list\[str\]\] | Dict mapping group names to lists of region IDs |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region1": ["M 0 0"],
...     "region2": ["M 10 0"],
...     "_metadata": {"groups": {"coastal": ["region1", "region2"]}}
... })
>>> geo.groups()
{'coastal': ['region1', 'region2']}
```

### hidden_ids

``` python
Outline.hidden_ids()
```

Get region IDs in the hidden layer.

#### Returns

| Name | Type        | Description                            |
|------|-------------|----------------------------------------|
|      | list\[str\] | List of region IDs in the hidden layer |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_temp": ["M 0 0 L 100 0"],
...     "_metadata": {"hidden": ["_temp"]}
... })
>>> geo.hidden_ids()
['_temp']
```

### layers_dict

``` python
Outline.layers_dict()
```

Get layers configuration dict for JavaScript props.

Returns a dict with overlay, underlay, annotation, and hidden keys if any layer configuration is present in metadata. Returns None if no layer configuration exists.

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, list\[str\]\] \| None | Dict with layer configuration or None |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"],
...     "_metadata": {"overlay": ["_border"], "underlay": ["_bg"]}
... })
>>> geo.layers_dict()
{'overlay': ['_border'], 'underlay': ['_bg']}
```

### main_regions

``` python
Outline.main_regions()
```

Get main regions (excluding overlay layer).

#### Returns

| Name | Type | Description |
|----|----|----|
|  | Regions | Regions object with main regions {regionId: \[element1, …\]} |
|  | Regions | (elements can be strings for v0.x or Element objects for v1.x) |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"],
...     "_metadata": {"overlay": ["_border"]}
... })
>>> geo.main_regions()
Regions({
  'region': ['M 0 0'],
})
```

### merge_layers

``` python
Outline.merge_layers(layers)
```

Merge provided layers with outline’s metadata.

Returns a new Outline with updated metadata containing the merged layers configuration. Explicit layers take priority over existing metadata.

This method follows the immutable pattern - the original Outline is unchanged and a new Outline is returned.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| layers | dict\[str, list\[str\]\] \| None | Optional explicit layer configuration with keys: underlay, overlay, annotation, hidden | *required* |

#### Returns

| Name | Type    | Description                                |
|------|---------|--------------------------------------------|
|      | Outline | New Outline with merged layers in metadata |

#### Examples

``` pycon
>>> outline = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"],
...     "_metadata": {"overlay": ["_border"]}
... })
>>> merged = outline.merge_layers({"underlay": ["_bg"]})
>>> merged.metadata
{'overlay': ['_border'], 'underlay': ['_bg']}
>>> merged = outline.merge_layers({"overlay": ["_custom"]})
>>> merged.metadata
{'overlay': ['_custom']}
```

### metadata_dict

``` python
Outline.metadata_dict(view_box=None)
```

Build outline metadata dict for JavaScript props.

Creates the outlineMetadata object sent to React components, containing viewBox and groups information.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| view_box | tuple\[float, float, float, float\] \| None | Optional override viewBox tuple. If None, uses self.viewbox() | `None` |

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, Any\] \| None | Dict with viewBox and groups, or None if no metadata |

#### Examples

``` pycon
>>> outline = Outline.from_dict({
...     "region1": ["M 0 0 L 100 100"],
...     "_metadata": {"groups": {"coastal": ["region1"]}}
... })
>>> outline.metadata_dict()
{'viewBox': '-2.0 -2.0 104.0 104.0', 'groups': {'coastal': ['region1']}}
```

### move_group

``` python
Outline.move_group(group_id, *region_ids)
```

Rename a region or merge multiple regions into a group (returns new Outline).

This is a fluent API for relabeling. It’s equivalent to calling `outline.relabel({group_id: list(region_ids)})`.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| group_id | str | New ID for the group | *required* |
| \*region_ids | str \| list\[str\] | Region IDs to include. Can be: - Multiple string args: move_group(“new”, “id1”, “id2”) - Single list arg: move_group(“new”, \[“id1”, “id2”\]) | `()` |

#### Returns

| Name | Type    | Description                        |
|------|---------|------------------------------------|
|      | Outline | New Outline with the group applied |

#### Raises

| Name | Type       | Description                  |
|------|------------|------------------------------|
|      | ValueError | If a region ID doesn’t exist |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "path_1": ["M 0 0 L 10 0"],
...     "path_2": ["M 20 0 L 30 0"],
...     "path_3": ["M 40 0 L 50 0"]
... })
>>> # Merge multiple regions
>>> geo2 = geo.move_group("combined", "path_1", "path_2")
>>> sorted(geo2.regions)
['combined', 'path_3']
>>> # Rename single region
>>> geo3 = geo.move_group("renamed", "path_3")
>>> "renamed" in geo3.regions
True
>>> # Pass list of IDs
>>> geo4 = geo.move_group("merged", ["path_1", "path_2", "path_3"])
>>> list(geo4.regions)
['merged']
```

### move_layer

``` python
Outline.move_layer(layer, *region_ids)
```

Move regions to the specified layer (returns new Outline object).

This is a fluent API for assigning regions to layers. Each region can only be in one layer at a time - calling this method removes the region from any previous layer assignment.

Use “main” to move regions back to the main (interactive) layer.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| layer | Literal\['main', 'underlay', 'overlay', 'annotation', 'hidden'\] | Target layer (“main”, “underlay”, “overlay”, “annotation”, or “hidden”). The “annotation” layer renders above hover/selection. | *required* |
| \*region_ids | str \| list\[str\] | Region IDs to move. Can be: - Multiple string args: move_layer(“overlay”, “id1”, “id2”) - Single list arg: move_layer(“overlay”, \[“id1”, “id2”\]) | `()` |

#### Returns

| Name | Type    | Description                                |
|------|---------|--------------------------------------------|
|      | Outline | New Outline with updated layer assignments |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"],
...     "_grid": ["M 0 50 L 100 50"]
... })
>>> # Move to overlay and underlay
>>> geo2 = (
...     geo.move_layer("overlay", "_border")
...        .move_layer("underlay", "_grid")
... )
>>> geo2.overlay_ids()
['_border']
>>> # Move back to main layer
>>> geo3 = geo2.move_layer("main", "_border")
>>> geo3.overlay_ids()
[]
>>> # Pass list of IDs
>>> geo4 = geo.move_layer("overlay", ["_border", "_grid"])
>>> sorted(geo4.overlay_ids())
['_border', '_grid']
```

### overlay_ids

``` python
Outline.overlay_ids()
```

Get region IDs in the overlay layer.

#### Returns

| Name | Type        | Description                             |
|------|-------------|-----------------------------------------|
|      | list\[str\] | List of region IDs in the overlay layer |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"],
...     "_metadata": {"overlay": ["_border"]}
... })
>>> geo.overlay_ids()
['_border']
```

### overlay_regions

``` python
Outline.overlay_regions()
```

Get overlay regions only.

#### Returns

| Name | Type | Description |
|----|----|----|
|  | Regions | Regions object with overlay regions {regionId: \[element1, …\]} |
|  | Regions | (elements can be strings for v0.x or Element objects for v1.x) |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"],
...     "_metadata": {"overlay": ["_border"]}
... })
>>> geo.overlay_regions()
Regions({
  '_border': ['M 0 0 L 100 0'],
})
```

### path_as_line

``` python
Outline.path_as_line(*region_ids)
```

Mark regions as lines described in path notation.

Some SVG paths represent lines (dividers, borders, grids) rather than filled shapes. This method stores the region IDs so that stroke-only aesthetics are automatically applied.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| \*region_ids | str | Region IDs containing line elements in path notation | `()` |

#### Returns

| Name | Type    | Description                                               |
|------|---------|-----------------------------------------------------------|
|      | Outline | New Outline object with line regions recorded in metadata |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0 L 100 100"],
...     "_divider": ["M 50 0 L 50 100"]
... })
>>> geo2 = geo.path_as_line("_divider")
>>> # Now _divider will use stroke-only rendering
```

### region_types

``` python
Outline.region_types()
```

Get aesthetic element type for each region.

Returns a mapping of region_id -\> element_type where element_type is one of “shape”, “line”, or “text” for aesthetic resolution purposes.

Priority: 1. metadata\[“lines_as_path”\] - explicit line override for path elements 2. Element’s element_name: - “line” → “line” - “text” → “text” - All others → “shape”

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, str\] | Dict mapping region IDs to their aesthetic element types |

#### Examples

``` pycon
>>> # v1.x format with mixed elements
>>> from shinymap.svg import Circle, Line, Text, Path
>>> outline = Outline(regions={
...     "region": [Circle(cx=50, cy=50, r=30)],
...     "_divider": [Line(x1=0, y1=50, x2=100, y2=50)],
...     "label": [Text(x=50, y=50, text="A")],
... }, metadata={})
>>> outline.region_types()
{'region': 'shape', '_divider': 'line', 'label': 'text'}

>>> # Path marked as line via path_as_line()
>>> outline = Outline(regions={
...     "_border": [Path(d="M 0 0 L 100 0")],
... }, metadata={}).path_as_line("_border")
>>> outline.region_types()
{'_border': 'line'}
```

### relabel

``` python
Outline.relabel(mapping)
```

Rename or merge regions (returns new Outline object).

This method applies relabeling transformations to create a new Outline object with renamed or merged regions. Original object is unchanged.

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| mapping | dict\[str, str \| list\[str\]\] | Dict mapping new IDs to old ID(s) - String value: rename single region (e.g., {“tokyo”: “path_5”}) - List value: merge multiple regions (e.g., {“hokkaido”: \[“path_1”, “path_2”\]}) | *required* |

#### Returns

| Name | Type    | Description                               |
|------|---------|-------------------------------------------|
|      | Outline | New Outline object with relabeled regions |

#### Raises

| Name | Type       | Description                           |
|------|------------|---------------------------------------|
|      | ValueError | If an old ID in mapping doesn’t exist |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "path_1": ["M 0 0 L 10 0"],
...     "path_2": ["M 20 0 L 30 0"],
...     "path_3": ["M 40 0 L 50 0"]
... })
>>> # Rename and merge
>>> geo2 = geo.relabel({
...     "region_a": ["path_1", "path_2"],  # Merge
...     "_border": "path_3"                 # Rename
... })
>>> geo2.regions.keys()
dict_keys(['region_a', '_border'])
```

### set_overlays

``` python
Outline.set_overlays(overlay_ids)
```

Set overlay region IDs in metadata (returns new Outline object).

#### Parameters

| Name        | Type        | Description                            | Default    |
|-------------|-------------|----------------------------------------|------------|
| overlay_ids | list\[str\] | List of region IDs to mark as overlays | *required* |

#### Returns

| Name | Type    | Description                                      |
|------|---------|--------------------------------------------------|
|      | Outline | New Outline object with updated overlay metadata |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_border": ["M 0 0 L 100 0"]
... })
>>> geo2 = geo.set_overlays(["_border"])
>>> geo2.overlay_ids()
['_border']
```

### to_dict

``` python
Outline.to_dict()
```

Export to dict in shinymap JSON format.

Automatically serializes elements: - v0.x format: Strings are kept as-is - v1.x format: Element objects are serialized to dicts via to_dict()

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, Any\] | Dict with \_metadata and region data (v0.x strings or v1.x element dicts) |

#### Examples

``` pycon
>>> # v0.x format (strings) - empty metadata is omitted
>>> outline = Outline.from_dict({"region": ["M 0 0"]})
>>> outline.to_dict()
{'region': ['M 0 0']}

>>> # v1.x format (elements)
>>> from shinymap.svg import Circle
>>> outline = Outline(regions={"r1": [Circle(cx=100, cy=100, r=50)]}, metadata={})
>>> outline.to_dict()
{'r1': [{'type': 'circle', 'cx': 100, 'cy': 100, 'r': 50}]}
```

### to_json

``` python
Outline.to_json(output_path)
```

Write outline to JSON file.

#### Parameters

| Name        | Type            | Description             | Default    |
|-------------|-----------------|-------------------------|------------|
| output_path | str \| PathType | Path to write JSON file | *required* |

#### Examples

``` pycon
>>> geo = Outline.from_svg("map.svg")  # doctest: +SKIP
>>> geo.to_json("output.json")  # doctest: +SKIP
```

### underlay_ids

``` python
Outline.underlay_ids()
```

Get region IDs in the underlay layer.

#### Returns

| Name | Type        | Description                              |
|------|-------------|------------------------------------------|
|      | list\[str\] | List of region IDs in the underlay layer |

#### Examples

``` pycon
>>> geo = Outline.from_dict({
...     "region": ["M 0 0"],
...     "_bg": ["M 0 0 L 100 0 L 100 100 L 0 100 Z"],
...     "_metadata": {"underlay": ["_bg"]}
... })
>>> geo.underlay_ids()
['_bg']
```

### update_metadata

``` python
Outline.update_metadata(metadata)
```

Update metadata (returns new Outline object).

Merges provided metadata with existing metadata. Existing keys are overwritten by new values.

#### Parameters

| Name     | Type             | Description               | Default    |
|----------|------------------|---------------------------|------------|
| metadata | dict\[str, Any\] | Dict of metadata to merge | *required* |

#### Returns

| Name | Type    | Description                              |
|------|---------|------------------------------------------|
|      | Outline | New Outline object with updated metadata |

#### Examples

``` pycon
>>> geo = Outline.from_dict({"region": ["M 0 0"]})
>>> geo2 = geo.update_metadata({
...     "source": "Natural Earth",
...     "license": "Public domain"
... })
>>> geo2.metadata["source"]
'Natural Earth'
```

### viewbox

``` python
Outline.viewbox(padding=0.02)
```

Get viewBox from metadata, or compute from outline coordinates.

Works with both v0.x (string paths) and v1.x (Element objects).

#### Parameters

| Name    | Type  | Description                                        | Default |
|---------|-------|----------------------------------------------------|---------|
| padding | float | Padding fraction for computed viewBox (default 2%) | `0.02`  |

#### Returns

| Name | Type | Description |
|----|----|----|
|  | tuple\[float, float, float, float\] | ViewBox tuple in format (x, y, width, height) |

#### Examples

``` pycon
>>> geo = Outline.from_dict({"a": ["M 0 0 L 100 100"]})
>>> geo.viewbox()  # Returns with 2% padding
(-2.0, -2.0, 104.0, 104.0)
```
