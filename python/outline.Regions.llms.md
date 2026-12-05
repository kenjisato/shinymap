# outline.Regions

``` python
outline.Regions()
```

Dictionary subclass with clean repr for region data.

This class wraps the regions dictionary to provide a more readable repr output while maintaining full dictionary compatibility.

## Examples

``` pycon
>>> from shinymap.svg import Circle
>>> regions = Regions({"r1": [Circle(cx=100, cy=100, r=50)]})
>>> regions
Regions({
  'r1': [Circle(cx=100, cy=100, r=50)],
})
```
