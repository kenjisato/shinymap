"""Japan prefecture and municipality maps for shinymap."""

from ._municipalities import municipalities
from ._prefectures import prefectures
from ._tile_grid import tile_grid

__all__ = [
    "__version__",
    "municipalities",
    "prefectures",
    "tile_grid",
]

__version__ = "0.1.0"
