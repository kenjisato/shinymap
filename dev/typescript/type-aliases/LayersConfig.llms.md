[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / LayersConfig

# Type Alias: LayersConfig

> **LayersConfig** = `object`

Defined in: [types.ts:619](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L619)

Nested layer configuration (new API).

Groups all layer settings under a single `layers` prop.

## Properties

### annotation?

> `optional` **annotation**: `string`\[\]

Defined in: [types.ts:625](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L625)

Group names to render in annotation layer (above hover/selection, always on top).

------------------------------------------------------------------------

### hidden?

> `optional` **hidden**: `string`\[\]

Defined in: [types.ts:627](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L627)

Group names to hide completely (not rendered).

------------------------------------------------------------------------

### overlay?

> `optional` **overlay**: `string`\[\]

Defined in: [types.ts:623](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L623)

Group names to render in overlay layer (above base regions).

------------------------------------------------------------------------

### underlay?

> `optional` **underlay**: `string`\[\]

Defined in: [types.ts:621](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L621)

Group names to render in underlay layer (below base regions).
