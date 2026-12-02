# kit.convert

``` python
kit.convert(
    input_path,
    output_path=None,
    relabel=None,
    overlay_ids=None,
    underlay_ids=None,
    hidden_ids=None,
    annotation_ids=None,
    lines_as_path_ids=None,
    metadata=None,
    extract_viewbox=True,
)
```

Convert SVG or JSON file to shinymap JSON format.

One-shot conversion that loads an SVG/JSON file and applies transformations.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| input_path | Path \| str | Path to input SVG or JSON file | *required* |
| output_path | Path \| str \| None | Optional path to write JSON output | `None` |
| relabel | dict\[str, str \| list\[str\]\] \| None | Dict mapping new_id to old_id(s) for relabeling/merging | `None` |
| overlay_ids | list\[str\] \| None | List of region IDs to mark as overlays | `None` |
| underlay_ids | list\[str\] \| None | List of region IDs to mark as underlays | `None` |
| hidden_ids | list\[str\] \| None | List of region IDs to mark as hidden | `None` |
| annotation_ids | list\[str\] \| None | List of region IDs to mark as annotations | `None` |
| lines_as_path_ids | list\[str\] \| None | List of region IDs to mark as lines (stroke-only) | `None` |
| metadata | dict\[str, Any\] \| None | Dict of metadata to merge | `None` |
| extract_viewbox | bool | If True, extract viewBox from SVG (ignored for JSON input) | `True` |

## Returns

| Name | Type             | Description                  |
|------|------------------|------------------------------|
|      | dict\[str, Any\] | Dict in shinymap JSON format |

## Examples

``` python
from shinymap.kit import convert

result = convert(
    "map.svg",
    "map.json",
    relabel={"tokyo": "path_1", "hokkaido": ["path_2", "path_3"]},
    overlay_ids=["_border"],
    underlay_ids=["_background"],
    hidden_ids=["_guides"],
    lines_as_path_ids=["_divider"],
    metadata={"source": "Custom SVG"},
)
```
