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

export const sequential = {
  blue: ["#eff6ff", "#bfdbfe", "#93c5fd", "#60a5fa", "#3b82f6", "#2563eb", "#1d4ed8"],
  green: ["#ecfdf3", "#bbf7d0", "#86efac", "#4ade80", "#22c55e", "#16a34a", "#15803d"],
  orange: ["#fff7ed", "#ffedd5", "#fed7aa", "#fdba74", "#fb923c", "#f97316", "#c2410c"],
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
