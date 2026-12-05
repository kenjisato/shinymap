[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / OutputMapProps

# Type Alias: OutputMapProps

> **OutputMapProps** = `object`

Defined in: [types.ts:749](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L749)

## Properties

### aes?

> `optional` **aes**: [`AesConfig`](../../typescript/type-aliases/AesConfig.llms.md)

Defined in: [types.ts:766](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L766)

Nested aesthetic configuration.

------------------------------------------------------------------------

### className?

> `optional` **className**: `string`

Defined in: [types.ts:755](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L755)

------------------------------------------------------------------------

### containerStyle?

> `optional` **containerStyle**: `React.CSSProperties`

Defined in: [types.ts:756](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L756)

------------------------------------------------------------------------

### fillColor?

> `optional` **fillColor**: `string` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `string`\>

Defined in: [types.ts:775](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L775)

------------------------------------------------------------------------

### fillOpacity?

> `optional` **fillOpacity**: `number` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:778](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L778)

------------------------------------------------------------------------

### layers?

> `optional` **layers**: [`LayersConfig`](../../typescript/type-aliases/LayersConfig.llms.md)

Defined in: [types.ts:770](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L770)

Nested layer configuration.

------------------------------------------------------------------------

### mode?

> `optional` **mode**: [`MapModeType`](../../typescript/type-aliases/MapModeType.llms.md) \| [`ModeConfig`](../../typescript/type-aliases/ModeConfig.llms.md)

Defined in: [types.ts:762](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L762)

Mode configuration. For output maps, typically “display” mode. Display mode enables hover but disables click, and uses indexed aesthetics to map values to visual styles.

------------------------------------------------------------------------

### onRegionClick()?

> `optional` **onRegionClick**: (`id`) =\> `void`

Defined in: [types.ts:784](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L784)

#### Parameters

##### id

[`RegionId`](../../typescript/type-aliases/RegionId.llms.md)

#### Returns

`void`

------------------------------------------------------------------------

### outlineMetadata?

> `optional` **outlineMetadata**: `OutlineMetadata`

Defined in: [types.ts:774](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L774)

Outline metadata containing group definitions.

------------------------------------------------------------------------

### regionOrder?

> `optional` **regionOrder**: [`RegionId`](../../typescript/type-aliases/RegionId.llms.md)\[\]

Defined in: [types.ts:752](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L752)

Region IDs in drawing order; JS objects put integer-like IDs first otherwise.

------------------------------------------------------------------------

### regionProps()?

> `optional` **regionProps**: (`args`) =\> `React.SVGProps`\<`SVGPathElement`\>

Defined in: [types.ts:786](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L786)

#### Parameters

##### args

`ResolveOutputAestheticArgs`

#### Returns

`React.SVGProps`\<`SVGPathElement`\>

------------------------------------------------------------------------

### regions

> **regions**: [`RegionsMap`](../../typescript/type-aliases/RegionsMap.llms.md)

Defined in: [types.ts:750](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L750)

------------------------------------------------------------------------

### resolveAesthetic()?

> `optional` **resolveAesthetic**: (`args`) =\> `AestheticStyle` \| `undefined`

Defined in: [types.ts:785](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L785)

#### Parameters

##### args

`ResolveOutputAestheticArgs`

#### Returns

`AestheticStyle` \| `undefined`

------------------------------------------------------------------------

### strokeColor?

> `optional` **strokeColor**: `string` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `string`\>

Defined in: [types.ts:777](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L777)

------------------------------------------------------------------------

### strokeWidth?

> `optional` **strokeWidth**: `number` \| `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:776](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L776)

------------------------------------------------------------------------

### tooltips?

> `optional` **tooltips**: [`TooltipMap`](../../typescript/type-aliases/TooltipMap.llms.md)

Defined in: [types.ts:753](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L753)

------------------------------------------------------------------------

### value?

> `optional` **value**: `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `number`\>

Defined in: [types.ts:783](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L783)

Region values (counts). Selection is derived from value \> 0. For display mode, values index into the aesIndexed arrays.

------------------------------------------------------------------------

### viewBox?

> `optional` **viewBox**: `string`

Defined in: [types.ts:754](https://github.com/kenjisato/shinymap/blob/2d21994fd0759b4459d2045d1d3a469131737f93/packages/shinymap/js/src/types.ts#L754)
