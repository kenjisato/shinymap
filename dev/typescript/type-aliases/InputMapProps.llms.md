[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / InputMapProps

# Type Alias: InputMapProps

> **InputMapProps** = `object`

Defined in: [types.ts:703](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L703)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](../../typescript/type-aliases/AesConfig.llms.md)

Defined in: [types.ts:718](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L718)

Nested aesthetic configuration.

------------------------------------------------------------------------

### className?

> `optional` **className**: `string`

Defined in: [types.ts:708](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L708)

------------------------------------------------------------------------

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:709](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L709)

------------------------------------------------------------------------

### fillColor?

> `optional` **fillColor**: `FillMap`

Defined in: [types.ts:706](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L706)

------------------------------------------------------------------------

### layers?

> `optional` **layers**: [`LayersConfig`](../../typescript/type-aliases/LayersConfig.llms.md)

Defined in: [types.ts:722](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L722)

Nested layer configuration.

------------------------------------------------------------------------

### mode?

> `optional` **mode**: [`MapModeType`](../../typescript/type-aliases/MapModeType.llms.md) \| [`ModeConfig`](../../typescript/type-aliases/ModeConfig.llms.md)

Defined in: [types.ts:714](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L714)

Mode configuration. Can be a string shorthand (“single”, “multiple”, “count”, “cycle”) or a full ModeConfig object for advanced options.

------------------------------------------------------------------------

### onChange()?

> `optional` **onChange**: (`value`) =\> `void`

Defined in: [types.ts:728](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L728)

#### Parameters

##### value

`Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

#### Returns

`void`

------------------------------------------------------------------------

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:726](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L726)

Outline metadata containing group definitions.

------------------------------------------------------------------------

### raw?

> `optional` **raw**: `boolean`

Defined in: [types.ts:736](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L736)

If true, return raw dict value to Shiny instead of transformed types. When false (default), single mode returns string\|null, multiple returns string\[\]. When true, all modes return Record\<RegionId, number\>.

------------------------------------------------------------------------

### regionProps()?

> `optional` **regionProps**: (`args`) =\> `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:730](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L730)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

------------------------------------------------------------------------

### regions

> **regions**: [`RegionsMap`](../../typescript/type-aliases/RegionsMap.llms.md)

Defined in: [types.ts:704](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L704)

------------------------------------------------------------------------

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) =\> `AestheticStyle` \| `undefined`

Defined in: [types.ts:729](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L729)

#### Parameters

##### args

`ResolveAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

------------------------------------------------------------------------

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](../../typescript/type-aliases/TooltipMap.llms.md)

Defined in: [types.ts:705](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L705)

------------------------------------------------------------------------

### value?

> `optional` **value**: `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:727](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L727)

------------------------------------------------------------------------

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:707](https://github.com/kenjisato/shinymap/blob/6c3305255f9279c92b3e6e61029b400f1ff81189/packages/shinymap/js/src/types.ts#L707)
