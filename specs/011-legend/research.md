# Research: Map legend

Findings from the code on dev at bda3055 that the plan relies on.

- **Annotation layer exists in both renderers.** `OutputMap.tsx` and `InputMap.tsx` draw `layers.annotation` after the selection and hover layers with `pointerEvents: "none"`; `StillLife` draws the same order (`_stilllife.py`, render layers). So legend regions in that layer are on top, never clickable, and drawn alike in apps and static figures.
- **A region can have its own aes entry.** `getAesForRegion` (`js/src/types.ts`) checks an entry keyed by the region ID first, then groups, then the element type, then `__all`. Non-interactive layers use the entry's `base`. So each legend square can get its own color without touching the author's aes.
- **Element attributes do not style.** `renderElement` takes fill and stroke from props (the aes), not from the element; a `Rect(fill=...)` alone would not show its color. Hence the aes entries (plan decision 3).
- **Rect and Text are supported** in outlines (`svg/_elements.py`) and in both renderers.
- **Per-value looks.** `_swatches.py` (#143) draws each value a mode can take through `StillLife` on a one-region sample; the legend reuses that lookup (plan decision 4), and both take the values from one function, `mode._values`.
- **`scale_qualitative` orders categories alphabetically** when it assigns colors; the legend follows the same order.
- **No font metrics in Python.** `_swatches.py` estimates label width at about 0.6 × font size per character; the legend does the same, with CJK characters counted as 1.0 × font size.
