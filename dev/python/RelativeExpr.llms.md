# RelativeExpr

``` python
RelativeExpr(property, operator, operand)
```

A deferred expression that references a parent property.

These expressions capture the intent to compute a value relative to a parent property. The library resolves them automatically during rendering when the parent context is available.

## Attributes

| Name | Type | Description |
|----|----|----|
| property | str | The parent property name (e.g., “stroke_width”) |
| operator | Literal\['+', '-', '\*', '/'\] | The mathematical operator (+, -, \*, /) |
| operand | float | The numeric value to apply with the operator |

## Examples

``` pycon
>>> from shinymap import PARENT
>>> expr = PARENT.stroke_width + 1
>>> expr.resolve(2.0)
3.0
```

## Methods

| Name | Description |
|----|----|
| [resolve](#shinymap.RelativeExpr.resolve) | Resolve this expression given the parent’s actual value. |
| [to_json](#shinymap.RelativeExpr.to_json) | Serialize for sending to JavaScript. |

### resolve

``` python
RelativeExpr.resolve(parent_value)
```

Resolve this expression given the parent’s actual value.

This method is called by the library’s resolution layer. You typically don’t need to call this directly.

#### Parameters

| Name         | Type  | Description                          | Default    |
|--------------|-------|--------------------------------------|------------|
| parent_value | float | The parent’s value for this property | *required* |

#### Returns

| Name | Type  | Description        |
|------|-------|--------------------|
|      | float | The computed value |

#### Examples

``` pycon
>>> expr = PARENT.stroke_width + 2
>>> expr.resolve(1.0)  # 1.0 + 2 = 3.0
3.0
```

### to_json

``` python
RelativeExpr.to_json()
```

Serialize for sending to JavaScript.

Returns a dict with a marker that JavaScript can detect and resolve at render time.
