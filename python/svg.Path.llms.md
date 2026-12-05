# svg.Path

``` python
svg.Path()
```

Path element with bounds calculation and JSON serialization.

Inherits all attributes from svg.Path: d: Path data (accepts string or list\[PathData\]) fill: Fill color (preserved but not used by shinymap) stroke: Stroke color (preserved but not used by shinymap) … and all other svg.Path attributes

## Note

Path data can be specified as either: 1. String: “M 0 0 L 100 0 L 100 100 Z” 2. List of PathData objects: \[M(0, 0), L(100, 0), L(100, 100), Z()\]

Internally, svg.py uses PathData objects. When serializing to JSON, these are converted to strings.

## Examples

``` pycon
>>> path = Path(d="M 0 0 L 100 0 L 100 100 Z")
>>> path.bounds()
(0.0, 0.0, 100.0, 100.0)

>>> from svg._path import M, L, Z
>>> path = Path(d=[M(0, 0), L(100, 0), L(100, 100), Z()])
>>> path.bounds()
(0.0, 0.0, 100.0, 100.0)
```
