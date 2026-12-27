# default_wash.glaze

``` python
default_wash.glaze(shape=MISSING, line=MISSING, text=MISSING)
```

Make a new wash from this one, changing only what you pass.

In watercolor, a glaze is a transparent layer painted over a dried wash: what you paint changes, and the wash shows through everywhere else.

Use it to change a few colors and keep the rest of a look, for example `default_wash.glaze(shape=aes.Shape(fill_color="aliceblue"))`: hovered and selected regions keep the default look. `Wash()` instead starts blank, with no hover or selection look unless you set one.

What you pass is laid over this wash property by property, in each state: a property you set replaces this wash’s, the others are kept. A state you leave out (`select`, `hover`) keeps this wash’s look, and one set to `None` has no look. A kind you leave out (`shape`, `line`, `text`) is kept as it is; a kind set to `None` drops this wash’s look for it and gets what `Wash()` gives: the built-in base look and no select or hover look. This wash is not changed.

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| shape | WashAestheticParam | The same values as in `Wash()`: an `aes.ByState`, one aesthetic (the base look), a dict shorthand for the base look, or None. | `MISSING` |
| line | WashAestheticParam | Same value types as `shape`. | `MISSING` |
| text | WashAestheticParam | Same value types as `shape`. | `MISSING` |

## Returns

| Name | Type | Description |
|----|----|----|
|  | WashResult | A new wash, with the same methods (`input_map`, `output_map`, `render_map`, `build`, `swatches`). |

## Examples

``` pycon
>>> from shinymap import aes, default_wash
>>> wc = default_wash.glaze(shape=aes.Shape(fill_color="aliceblue"))
>>> wc.config.shape.base.fill_color
'aliceblue'
>>> wc.config.shape.select == default_wash.config.shape.select
True
```
