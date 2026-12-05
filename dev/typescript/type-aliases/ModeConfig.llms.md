[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / ModeConfig

# Type Alias: ModeConfig

> **ModeConfig** = `object`

Defined in: [types.ts:274](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L274)

Mode configuration object (nested API).

Python normalizes string mode to this full config before sending to JS.

## Properties

### aesIndexed?

> `optional` **aesIndexed**: `AesIndexedConfig`

Defined in: [types.ts:285](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L285)

Indexed aesthetic for multi-state visual feedback (Cycle, Count modes)

------------------------------------------------------------------------

### allowDeselect?

> `optional` **allowDeselect**: `boolean`

Defined in: [types.ts:277](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L277)

Allow deselection in single mode

------------------------------------------------------------------------

### clickable?

> `optional` **clickable**: `boolean`

Defined in: [types.ts:287](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L287)

Enable click events in display mode. Default is false.

------------------------------------------------------------------------

### maxCount?

> `optional` **maxCount**: `number`

Defined in: [types.ts:283](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L283)

Count mode: highest count used to pick an indexed aesthetic (counts above share it)

------------------------------------------------------------------------

### maxSelection?

> `optional` **maxSelection**: `number`

Defined in: [types.ts:279](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L279)

Maximum number of regions that can be selected (multiple mode)

------------------------------------------------------------------------

### n?

> `optional` **n**: `number`

Defined in: [types.ts:281](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L281)

Number of states for cycle mode. Counts advance modulo n.

------------------------------------------------------------------------

### type

> **type**: [`MapModeType`](../../typescript/type-aliases/MapModeType.llms.md)

Defined in: [types.ts:275](https://github.com/kenjisato/shinymap/blob/d2176c54f33692aad808210143ecb0483226655e/packages/shinymap/js/src/types.ts#L275)
