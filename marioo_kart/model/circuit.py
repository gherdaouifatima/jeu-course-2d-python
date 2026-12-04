from model.road_tile import RoadTile
from constants import TILE_SIZE


class Circuit:
    """Représente le circuit sous forme d'une grille de cases."""

    def __init__(self, grid: list[list[RoadTile]]) -> None:
        """Initialise la grille et les dimensions du circuit."""
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """Récupère une case à partir de sa colonne et de sa ligne."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """Récupère une case à partir de coordonnées en pixels."""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """Retourne la largeur du circuit en pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Retourne la hauteur du circuit en pixels."""
        return self.rows * TILE_SIZE