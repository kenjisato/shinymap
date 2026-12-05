[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / LayersConfig

# Type Alias: LayersConfig

> **LayersConfig** = `object`

Defined in: [types.ts:683](https://github.com/kenjisato/shinymap/blob/9ca0104e63b4434135c2e05c4cf16bc032efdbe5/packages/shinymap/js/src/types.ts#L683)

Nested layer configuration (new API).

Groups all layer settings under a single `layers` prop.

## Properties

### annotation?

> `optional` **annotation**: `string`\[\]

Defined in: [types.ts:689](https://github.com/kenjisato/shinymap/blob/9ca0104e63b4434135c2e05c4cf16bc032efdbe5/packages/shinymap/js/src/types.ts#L689)

Group names to render in annotation layer (above hover/selection, always on top).

------------------------------------------------------------------------

### hidden?

> `optional` **hidden**: `string`\[\]

Defined in: [types.ts:691](https://github.com/kenjisato/shinymap/blob/9ca0104e63b4434135c2e05c4cf16bc032efdbe5/packages/shinymap/js/src/types.ts#L691)

Group names to hide completely (not rendered).

------------------------------------------------------------------------

### overlay?

> `optional` **overlay**: `string`\[\]

Defined in: [types.ts:687](https://github.com/kenjisato/shinymap/blob/9ca0104e63b4434135c2e05c4cf16bc032efdbe5/packages/shinymap/js/src/types.ts#L687)

Group names to render in overlay layer (above base regions).

------------------------------------------------------------------------

### underlay?

> `optional` **underlay**: `string`\[\]

Defined in: [types.ts:685](https://github.com/kenjisato/shinymap/blob/9ca0104e63b4434135c2e05c4cf16bc032efdbe5/packages/shinymap/js/src/types.ts#L685)

Group names to render in underlay layer (below base regions).
