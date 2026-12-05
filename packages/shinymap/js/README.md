# shinymap (JS)

Core React/TypeScript package for rendering interactive region maps. It ships no geometry; it exposes primitives that language adapters or applications can build upon.

## Exports

- `InputMap` – interactive SVG map supporting single selection, multi-selection, cycle, and count modes.
- `OutputMap` – display map with optional click events via Display mode.
- `palette`, `neutrals`, `qualitative`, `sequential` – the bundled color palettes.
- `renderInputMap` / `renderOutputMap` – helpers to imperatively mount the components into non-React hosts (e.g., Shiny bindings).
- Type aliases for regions, tooltips, aesthetics, and props.

## Features

- **Mode support**: single, multiple, cycle (finite state), count (unbounded/capped), display (output)
- **Hierarchical aesthetics**: base/hover/select states, per-region overrides
- **Indexed aesthetics**: array-indexed colors for cycle/count/display modes
- **Polymorphic elements**: Circle, Rect, Ellipse, Path, Polygon, Line, Text
- **Layer system**: underlays, overlays, hidden layers with automatic prefix detection
- **Value-based selection**: selection derived from `value > 0` (unified model)

## Usage

```tsx
import { InputMap, type RegionsMap } from "shinymap";

const regions: RegionsMap = {
  a: "M0 0 L40 0 L40 40 L0 40 Z",
  b: "M50 0 L90 0 L90 40 L50 40 Z",
};

function Example() {
  const [value, setValue] = useState<Record<string, number>>({});

  return (
    <div style={{ width: 240, height: 240 }}>
      <InputMap
        regions={regions}
        value={value}
        onChange={setValue}
        mode={{ type: "single" }}
      />
    </div>
  );
}
```

A minimal demo lives under `demo/` (its regions are in `demo/regions.json`).
