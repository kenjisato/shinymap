// Lightweight palette helpers (no dependencies).
export const neutrals = {
  stroke: "#1f2937", // slate-800
  strokeActive: "#0f172a", // slate-900
  fill: "#e2e8f0", // slate-200
};

// Okabe–Ito without black (https://jfly.uni-koeln.de/color/); same as Python's QUALITATIVE
export const qualitative = [
  "#e69f00", // orange
  "#56b4e9", // sky blue
  "#009e73", // bluish green
  "#f0e442", // yellow
  "#0072b2", // blue
  "#d55e00", // vermillion
  "#cc79a7", // reddish purple
];

// R's hcl.colors(7, "Blues 3" | "Greens 3" | "Oranges", rev = TRUE); same as Python's SEQUENTIAL_*
export const sequential = {
  blue: ["#f9f9f9", "#d8e9ff", "#adccf6", "#79abe2", "#2c86ca", "#005d9a", "#00366c"],
  green: ["#f9f9f9", "#d9f1de", "#acddb6", "#74c286", "#20a14e", "#0d7434", "#004616"],
  orange: ["#fef5ec", "#ffdebf", "#ffbb80", "#f7921e", "#e96200", "#b84200", "#802a07"],
};

export type Palette = {
  neutrals: typeof neutrals;
  qualitative: string[];
  sequential: typeof sequential;
};

// TODO: Extend palettes to cover popular schemes as needs emerge.
export const palette: Palette = {
  neutrals,
  qualitative,
  sequential,
};
