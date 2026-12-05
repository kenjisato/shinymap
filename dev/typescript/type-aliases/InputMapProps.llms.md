[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / InputMapProps

# Type Alias: InputMapProps

> **InputMapProps** = `object`

Defined in: [types.ts:703](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L703)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](../../typescript/type-aliases/AesConfig.llms.md)

Defined in: [types.ts:720](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L720)

Nested aesthetic configuration.

------------------------------------------------------------------------

### className?

> `optional` **className**: `string`

Defined in: [types.ts:710](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L710)

------------------------------------------------------------------------

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:711](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L711)

------------------------------------------------------------------------

### fillColor?

> `optional` **fillColor**: `FillMap`

Defined in: [types.ts:708](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L708)

------------------------------------------------------------------------

### layers?

> `optional` **layers**: [`LayersConfig`](../../typescript/type-aliases/LayersConfig.llms.md)

Defined in: [types.ts:724](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L724)

Nested layer configuration.

------------------------------------------------------------------------

### mode?

> `optional` **mode**: [`MapModeType`](../../typescript/type-aliases/MapModeType.llms.md) \| [`ModeConfig`](../../typescript/type-aliases/ModeConfig.llms.md)

Defined in: [types.ts:716](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L716)

Mode configuration. Can be a string shorthand (“single”, “multiple”, “count”, “cycle”) or a full ModeConfig object for advanced options.

------------------------------------------------------------------------

### onChange()?

> `optional` **onChange**: (`value`) =\> `void`

Defined in: [types.ts:730](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L730)

#### Parameters

##### value

`Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

#### Returns

`void`

------------------------------------------------------------------------

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:728](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L728)

Outline metadata containing group definitions.

------------------------------------------------------------------------

### raw?

> `optional` **raw**: `boolean`

Defined in: [types.ts:738](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L738)

If true, return raw dict value to Shiny instead of transformed types. When false (default), single mode returns string\|null, multiple returns string\[\]. When true, all modes return Record\<RegionId, number\>.

------------------------------------------------------------------------

### regionOrder?

> `optional` **regionOrder**: [`RegionId`](../../typescript/type-aliases/RegionId.llms.md)\[\]

Defined in: [types.ts:706](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L706)

Region IDs in drawing order; JS objects put integer-like IDs first otherwise.

------------------------------------------------------------------------

### regionProps()?

> `optional` **regionProps**: (`args`) =\> `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:732](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L732)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

------------------------------------------------------------------------

### regions

> **regions**: [`RegionsMap`](../../typescript/type-aliases/RegionsMap.llms.md)

Defined in: [types.ts:704](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L704)

------------------------------------------------------------------------

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) =\> `AestheticStyle` \| `undefined`

Defined in: [types.ts:731](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L731)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

------------------------------------------------------------------------

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](../../typescript/type-aliases/TooltipMap.llms.md)

Defined in: [types.ts:707](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L707)

------------------------------------------------------------------------

### value?

> `optional` **value**: `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:729](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L729)

------------------------------------------------------------------------

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:709](https://github.com/kenjisato/shinymap/blob/b35e44a97bdd07a1dea9b038e4e39ac311d7ff26/packages/shinymap/js/src/types.ts#L709)
