# aes.ByState

``` python
aes.ByState(base=MISSING, *, select=MISSING, hover=MISSING)
```

Container for element aesthetics across interaction states.

Groups base, select, and hover aesthetics for a single element type. The type parameter T is constrained to BaseAesthetic subclasses (ShapeAesthetic, LineAesthetic, TextAesthetic).

## Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| base | T \| None \| MissingType | Aesthetic for the default/base state (positional). MISSING = inherit from library default, None = invisible. | `MISSING` |
| select | T \| None \| MissingType | Aesthetic override when region is selected. MISSING = the look of the wash below (in `Wash()`: none; in `WashResult.glaze` or `aes=`: the wash’s), None = no selection effect. | `MISSING` |
| hover | T \| None \| MissingType | Aesthetic override when region is hovered. MISSING = the look of the wash below (in `Wash()`: none; in `WashResult.glaze` or `aes=`: the wash’s), None = no hover effect. | `MISSING` |

## Examples

``` pycon
>>> from shinymap import aes, PARENT

>>> # Full form with all states
>>> shape_states = aes.ByState(
...     aes.Shape(fill_color="aliceblue"),
...     select=aes.Shape(fill_color="lightskyblue"),
...     hover=aes.Shape(stroke_width=PARENT.stroke_width + 2),
... )

>>> # Base only (select/hover come from the wash below)
>>> line_states = aes.ByState(aes.Line(stroke_color="steelblue"))
```

## Methods

| Name | Description |
|----|----|
| [from_dict](#shinymap.aes.ByState.from_dict) | Convert dict with base/select/hover keys to ByState. |
| [resolve_for_region](#shinymap.aes.ByState.resolve_for_region) | Resolve the final aesthetic for a region given its state. |
| [to_dict](#shinymap.aes.ByState.to_dict) | Convert to dict with type key, recursively converting nested aesthetics. |
| [to_js_dict](#shinymap.aes.ByState.to_js_dict) | Convert to dict format for JavaScript consumption. |

### from_dict

``` python
aes.ByState.from_dict(d)
```

Convert dict with base/select/hover keys to ByState.

Recursively deserializes nested aesthetic dicts using \_leaf_from_dict().

### resolve_for_region

``` python
aes.ByState.resolve_for_region(
    wash_default,
    is_selected=False,
    is_hovered=False,
)
```

Resolve the final aesthetic for a region given its state.

Chain: wash_default → base → select (if selected) → hover (if hovered)

#### Parameters

| Name | Type | Description | Default |
|----|----|----|----|
| wash_default | BaseAesthetic | The wash config default aesthetic for this element type | *required* |
| is_selected | bool | Whether the region is currently selected | `False` |
| is_hovered | bool | Whether the region is currently hovered | `False` |

#### Returns

| Name | Type          | Description                |
|------|---------------|----------------------------|
|      | BaseAesthetic | A fully resolved aesthetic |

#### Examples

``` pycon
>>> from shinymap import aes, PARENT
>>> default = aes.Shape(fill_color="gainsboro", stroke_width=1.0)
>>> states = aes.ByState(
...     base=aes.Shape(fill_color="royalblue"),
...     select=aes.Shape(fill_color="navy"),
...     hover=aes.Shape(stroke_width=PARENT.stroke_width + 1),
... )
>>> # Not selected, not hovered
>>> resolved = states.resolve_for_region(default)
>>> resolved.fill_color
'royalblue'
>>> resolved.stroke_width  # inherited from default
1.0
>>> # Selected and hovered
>>> resolved = states.resolve_for_region(default, is_selected=True, is_hovered=True)
>>> resolved.fill_color  # from select
'navy'
>>> resolved.stroke_width  # 1.0 + 1 from hover
2.0
```

### to_dict

``` python
aes.ByState.to_dict()
```

Convert to dict with type key, recursively converting nested aesthetics.

### to_js_dict

``` python
aes.ByState.to_js_dict()
```

Convert to dict format for JavaScript consumption.

Unlike to_dict(), this produces a simplified format without type discriminators, suitable for direct use by React components.

#### Returns

| Name | Type | Description |
|----|----|----|
|  | dict\[str, Any\] | Dict with keys: base, select, hover |
|  | dict\[str, Any\] | Each value is a dict of aesthetic properties (snake_case keys). |
