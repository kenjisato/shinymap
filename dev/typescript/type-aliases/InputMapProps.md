[**shinymap TypeScript API**](../index.md)

***

[shinymap TypeScript API](../index.md) / InputMapProps

# Type Alias: InputMapProps

> **InputMapProps** = `object`

Defined in: [types.ts:639](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L639)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](AesConfig.md)

Defined in: [types.ts:656](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L656)

Nested aesthetic configuration.

***

### className?

> `optional` **className**: `string`

Defined in: [types.ts:646](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L646)

***

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:647](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L647)

***

### fillColor?

> `optional` **fillColor**: `FillMap`

Defined in: [types.ts:644](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L644)

***

### layers?

> `optional` **layers**: [`LayersConfig`](LayersConfig.md)

Defined in: [types.ts:660](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L660)

Nested layer configuration.

***

### mode?

> `optional` **mode**: [`MapModeType`](MapModeType.md) \| [`ModeConfig`](ModeConfig.md)

Defined in: [types.ts:652](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L652)

Mode configuration. Can be a string shorthand ("single", "multiple", "count", "cycle")
or a full ModeConfig object for advanced options.

***

### onChange()?

> `optional` **onChange**: (`value`) => `void`

Defined in: [types.ts:666](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L666)

#### Parameters

##### value

`Record`\<[`RegionId`](RegionId.md), `number`\>

#### Returns

`void`

***

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:664](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L664)

Outline metadata containing group definitions.

***

### raw?

> `optional` **raw**: `boolean`

Defined in: [types.ts:674](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L674)

If true, return raw dict value to Shiny instead of transformed types.
When false (default), single mode returns string|null, multiple returns string[].
When true, all modes return Record<RegionId, number>.

***

### regionOrder?

> `optional` **regionOrder**: [`RegionId`](RegionId.md)[]

Defined in: [types.ts:642](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L642)

Region IDs in drawing order; JS objects put integer-like IDs first otherwise.

***

### regionProps()?

> `optional` **regionProps**: (`args`) => `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:668](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L668)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

***

### regions

> **regions**: [`RegionsMap`](RegionsMap.md)

Defined in: [types.ts:640](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L640)

***

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) => `AestheticStyle` \| `undefined`

Defined in: [types.ts:667](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L667)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

***

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](TooltipMap.md)

Defined in: [types.ts:643](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L643)

***

### value?

> `optional` **value**: `Record`\<[`RegionId`](RegionId.md), `number`\>

Defined in: [types.ts:665](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L665)

***

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:645](https://github.com/kenjisato/shinymap/blob/73ed46b0f394a8b6aff4647feabd05b64c23e0fa/packages/shinymap/js/src/types.ts#L645)
