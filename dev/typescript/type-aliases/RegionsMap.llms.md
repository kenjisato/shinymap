[**shinymap TypeScript API**](../../typescript/index.llms.md)

------------------------------------------------------------------------

[shinymap TypeScript API](../../typescript/index.llms.md) / RegionsMap

# Type Alias: RegionsMap

> **RegionsMap** = `Record`\<[`RegionId`](../../typescript/type-aliases/RegionId.llms.md), `string` \| `string`\[\] \| `Element` \| `Element`\[\]\>

Defined in: [types.ts:137](https://github.com/kenjisato/shinymap/blob/6b8dc92e02a0014ee90ea627cca92aafabc31aba/packages/shinymap/js/src/types.ts#L137)

Regions map supports both v0.x (string paths) and v1.x (polymorphic elements): - v0.x: string \| string\[\] (treated as path elements) - v1.x: Element \| Element\[\] (any SVG element type)

Examples: v0.x: { “region1”: “M 0 0 L 10 10” } v0.x: { “region1”: \[“M 0 0 L 10 10”, “M 20 20 L 30 30”\] } v1.x: { “region1”: { type: “circle”, cx: 50, cy: 50, r: 30 } } v1.x: { “region1”: \[{ type: “circle”, … }, { type: “rect”, … }\] }
