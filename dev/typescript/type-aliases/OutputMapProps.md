[**shinymap TypeScript API**](../index.md)

***

[shinymap TypeScript API](../index.md) / OutputMapProps

# Type Alias: OutputMapProps

> **OutputMapProps** = `object`

Defined in: [types.ts:685](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L685)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](AesConfig.md)

Defined in: [types.ts:702](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L702)

Nested aesthetic configuration.

***

### className?

> `optional` **className**: `string`

Defined in: [types.ts:691](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L691)

***

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:692](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L692)

***

### fillColor?

> `optional` **fillColor**: `string` \| `Record`\<[`RegionId`](RegionId.md), `string`\>

Defined in: [types.ts:711](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L711)

***

### fillOpacity?

> `optional` **fillOpacity**: `number` \| `Record`\<[`RegionId`](RegionId.md), `number`\>

Defined in: [types.ts:714](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L714)

***

### layers?

> `optional` **layers**: [`LayersConfig`](LayersConfig.md)

Defined in: [types.ts:706](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L706)

Nested layer configuration.

***

### mode?

> `optional` **mode**: [`MapModeType`](MapModeType.md) \| [`ModeConfig`](ModeConfig.md)

Defined in: [types.ts:698](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L698)

Mode configuration. For output maps, typically "display" mode.
Display mode enables hover but disables click, and uses indexed
aesthetics to map values to visual styles.

***

### onRegionClick()?

> `optional` **onRegionClick**: (`id`) => `void`

Defined in: [types.ts:720](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L720)

#### Parameters

##### id

[`RegionId`](RegionId.md)

#### Returns

`void`

***

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:710](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L710)

Outline metadata containing group definitions.

***

### regionOrder?

> `optional` **regionOrder**: [`RegionId`](RegionId.md)[]

Defined in: [types.ts:688](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L688)

Region IDs in drawing order; JS objects put integer-like IDs first otherwise.

***

### regionProps()?

> `optional` **regionProps**: (`args`) => `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:722](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L722)

#### Parameters

##### args

`ResolveOutputAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

***

### regions

> **regions**: [`RegionsMap`](RegionsMap.md)

Defined in: [types.ts:686](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L686)

***

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) => `AestheticStyle` \| `undefined`

Defined in: [types.ts:721](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L721)

#### Parameters

##### args

`ResolveOutputAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

***

### strokeColor?

> `optional` **strokeColor**: `string` \| `Record`\<[`RegionId`](RegionId.md), `string`\>

Defined in: [types.ts:713](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L713)

***

### strokeWidth?

> `optional` **strokeWidth**: `number` \| `Record`\<[`RegionId`](RegionId.md), `number`\>

Defined in: [types.ts:712](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L712)

***

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](TooltipMap.md)

Defined in: [types.ts:689](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L689)

***

### value?

> `optional` **value**: `Record`\<[`RegionId`](RegionId.md), `number`\>

Defined in: [types.ts:719](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L719)

Region values (counts). Selection is derived from value > 0.
For display mode, values index into the aesIndexed arrays.

***

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:690](https://github.com/kenjisato/shinymap/blob/39b4f172b6bf98c38eb6947ca8bf3c33b1162719/packages/shinymap/js/src/types.ts#L690)
