[**shinymap TypeScript API**](../index.md)

***

[shinymap TypeScript API](../index.md) / LayersConfig

# Type Alias: LayersConfig

> **LayersConfig** = `object`

Defined in: [types.ts:619](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L619)

Nested layer configuration (new API).

Groups all layer settings under a single `layers` prop.

## Properties

### annotation?

> `optional` **annotation**: `string`[]

Defined in: [types.ts:625](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L625)

Group names to render in annotation layer (above hover/selection, always on top).

***

### hidden?

> `optional` **hidden**: `string`[]

Defined in: [types.ts:627](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L627)

Group names to hide completely (not rendered).

***

### overlay?

> `optional` **overlay**: `string`[]

Defined in: [types.ts:623](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L623)

Group names to render in overlay layer (above base regions).

***

### underlay?

> `optional` **underlay**: `string`[]

Defined in: [types.ts:621](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L621)

Group names to render in underlay layer (below base regions).
