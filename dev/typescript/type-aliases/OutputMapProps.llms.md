[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / OutputMapProps

# Type Alias: OutputMapProps

> **OutputMapProps** = `object`

Defined in: [types.ts:747](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L747)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](../../typescript/type-aliases/AesConfig.llms.md)

Defined in: [types.ts:762](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L762)

Nested aesthetic configuration.

------------------------------------------------------------------------

### className?

> `optional` **className**: `string`

Defined in: [types.ts:751](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L751)

------------------------------------------------------------------------

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:752](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L752)

------------------------------------------------------------------------

### fillColor?

> `optional` **fillColor**: `string` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `string`\>

Defined in: [types.ts:771](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L771)

------------------------------------------------------------------------

### fillOpacity?

> `optional` **fillOpacity**: `number` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:774](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L774)

------------------------------------------------------------------------

### layers?

> `optional` **layers**: [`LayersConfig`](../../typescript/type-aliases/LayersConfig.llms.md)

Defined in: [types.ts:766](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L766)

Nested layer configuration.

------------------------------------------------------------------------

### mode?

> `optional` **mode**: [`MapModeType`](../../typescript/type-aliases/MapModeType.llms.md) \| [`ModeConfig`](../../typescript/type-aliases/ModeConfig.llms.md)

Defined in: [types.ts:758](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L758)

Mode configuration. For output maps, typically “display” mode. Display mode enables hover but disables click, and uses indexed aesthetics to map values to visual styles.

------------------------------------------------------------------------

### onRegionClick()?

> `optional` **onRegionClick**: (`id`) =\> `void`

Defined in: [types.ts:780](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L780)

#### Parameters

##### id

[`RegionId`](../../typescript/type-aliases/RegionId.llms.md)

#### Returns

`void`

------------------------------------------------------------------------

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:770](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L770)

Outline metadata containing group definitions.

------------------------------------------------------------------------

### regionProps()?

> `optional` **regionProps**: (`args`) =\> `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:782](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L782)

#### Parameters

##### args

`ResolveOutputAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

------------------------------------------------------------------------

### regions

> **regions**: [`RegionsMap`](../../typescript/type-aliases/RegionsMap.llms.md)

Defined in: [types.ts:748](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L748)

------------------------------------------------------------------------

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) =\> `AestheticStyle` \| `undefined`

Defined in: [types.ts:781](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L781)

#### Parameters

##### args

`ResolveOutputAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

------------------------------------------------------------------------

### strokeColor?

> `optional` **strokeColor**: `string` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `string`\>

Defined in: [types.ts:773](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L773)

------------------------------------------------------------------------

### strokeWidth?

> `optional` **strokeWidth**: `number` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:772](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L772)

------------------------------------------------------------------------

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](../../typescript/type-aliases/TooltipMap.llms.md)

Defined in: [types.ts:749](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L749)

------------------------------------------------------------------------

### value?

> `optional` **value**: `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:779](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L779)

Region values (counts). Selection is derived from value \> 0. For display mode, values index into the aesIndexed arrays.

------------------------------------------------------------------------

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:750](https://github.com/kenjisato/shinymap/blob/4e32c3b40d8ccf19aa7d15f9b35dbc58afa41c9c/packages/shinymap/js/src/types.ts#L750)
