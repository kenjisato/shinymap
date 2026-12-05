[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / InputMapProps

# Type Alias: InputMapProps

> **InputMapProps** = `object`

Defined in: [types.ts:639](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L639)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](../../typescript/type-aliases/AesConfig.llms.md)

Defined in: [types.ts:656](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L656)

Nested aesthetic configuration.

------------------------------------------------------------------------

### className?

> `optional` **className**: `string`

Defined in: [types.ts:646](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L646)

------------------------------------------------------------------------

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:647](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L647)

------------------------------------------------------------------------

### fillColor?

> `optional` **fillColor**: `FillMap`

Defined in: [types.ts:644](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L644)

------------------------------------------------------------------------

### layers?

> `optional` **layers**: [`LayersConfig`](../../typescript/type-aliases/LayersConfig.llms.md)

Defined in: [types.ts:660](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L660)

Nested layer configuration.

------------------------------------------------------------------------

### mode?

> `optional` **mode**: [`MapModeType`](../../typescript/type-aliases/MapModeType.llms.md) \| [`ModeConfig`](../../typescript/type-aliases/ModeConfig.llms.md)

Defined in: [types.ts:652](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L652)

Mode configuration. Can be a string shorthand (“single”, “multiple”, “count”, “cycle”) or a full ModeConfig object for advanced options.

------------------------------------------------------------------------

### onChange()?

> `optional` **onChange**: (`value`) =\> `void`

Defined in: [types.ts:666](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L666)

#### Parameters

##### value

`Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

#### Returns

`void`

------------------------------------------------------------------------

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:664](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L664)

Outline metadata containing group definitions.

------------------------------------------------------------------------

### raw?

> `optional` **raw**: `boolean`

Defined in: [types.ts:674](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L674)

If true, return raw dict value to Shiny instead of transformed types. When false (default), single mode returns string\|null, multiple returns string\[\]. When true, all modes return Record\<RegionId, number\>.

------------------------------------------------------------------------

### regionOrder?

> `optional` **regionOrder**: [`RegionId`](../../typescript/type-aliases/RegionId.llms.md)\[\]

Defined in: [types.ts:642](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L642)

Region IDs in drawing order; JS objects put integer-like IDs first otherwise.

------------------------------------------------------------------------

### regionProps()?

> `optional` **regionProps**: (`args`) =\> `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:668](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L668)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

------------------------------------------------------------------------

### regions

> **regions**: [`RegionsMap`](../../typescript/type-aliases/RegionsMap.llms.md)

Defined in: [types.ts:640](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L640)

------------------------------------------------------------------------

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) =\> `AestheticStyle` \| `undefined`

Defined in: [types.ts:667](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L667)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

------------------------------------------------------------------------

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](../../typescript/type-aliases/TooltipMap.llms.md)

Defined in: [types.ts:643](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L643)

------------------------------------------------------------------------

### value?

> `optional` **value**: `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:665](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L665)

------------------------------------------------------------------------

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:645](https://github.com/kenjisato/shinymap/blob/b2dca494c1db2a1aa7c3688239ccc57710d8ebb3/packages/shinymap/js/src/types.ts#L645)
