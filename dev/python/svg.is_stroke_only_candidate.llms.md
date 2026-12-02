# svg.is_stroke_only_candidate

``` python
svg.is_stroke_only_candidate(elements)
```

Detect if elements are likely intended as lines rather than filled shapes.

Uses heuristics to suggest paths that might be lines: 1. Native Line elements (SVG ) 2. Elements with fill=“none” or fill=“transparent” 3. Open paths (path data not ending with ‘z’ or ‘Z’)

## Parameters

| Name     | Type | Description                       | Default    |
|----------|------|-----------------------------------|------------|
| elements | list | List of SVG elements for a region | *required* |

## Returns

| Name | Type | Description                                  |
|------|------|----------------------------------------------|
|      | bool | True if the region appears to be stroke-only |

## Examples

``` pycon
>>> is_stroke_only_candidate([Line(x1=0, y1=0, x2=100, y2=100)])
True
>>> is_stroke_only_candidate([Path(d="M 0 0 L 100 100")])
True
>>> is_stroke_only_candidate([Path(d="M 0 0 L 100 0 L 100 100 Z")])
False
```
