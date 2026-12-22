"""Japan prefecture and municipality maps for shinymap."""

from ._municipalities import municipalities, municipality_codes
from ._prefectures import prefectures
from ._tile_grid import tile_grid

__all__ = [
    "__version__",
    "municipalities",
    "municipality_codes",
    "prefectures",
    "tile_grid",
]

__version__ = "0.2.0"
