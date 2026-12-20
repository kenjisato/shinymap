"""Core Shiny for Python bindings for the shinymap renderer."""

from __future__ import annotations

__version__ = "0.5.1-dev"

from . import aes, outline, svg, types, ui, utils
from ._legend import Legend
from ._map import Map
from ._stilllife import StillLife
from .outline import Outline
from .relative import (
    PARENT,
    AestheticConfig,
    RegionState,
    RelativeExpr,
    preview_region,
    resolve_region,
)

# Re-export from ui for convenience
from .ui import (
    default_wash,
    input_checkbox_group,
    input_map,
    input_radio_buttons,
    output_map,
    render_map,
    swatches,
    update_map,
)
from .uicore import Wash

__all__ = [
    "__version__",
    "Outline",
    "Map",
    "Legend",
    "StillLife",
    "render_map",
    "swatches",
    "input_map",
    "input_radio_buttons",
    "input_checkbox_group",
    "output_map",
    "update_map",
    # Wash factory (watercolor-inspired aesthetic configuration)
    "Wash",
    "default_wash",  # the Wash behind input_map/output_map/render_map
    # Aesthetic module (aes.Shape(), aes.Line(), aes.color, aes.line, aes.default)
    "aes",
    # PARENT proxy and relative expressions
    "PARENT",
    "RelativeExpr",
    # Aesthetic debugging utilities
    "RegionState",
    "AestheticConfig",
    "resolve_region",
    "preview_region",
    # Subpackages
    "outline",  # Outline utilities
    "svg",  # SVG element classes (Circle, Path, etc.)
    "types",  # Type definitions (MapBuilder, etc.)
    "ui",  # UI components (input_map, output_map, etc.)
    "utils",  # Utility functions (linspace, path_bb, strip_unit)
]
