import pygame
from constants import TILE_SIZE, DEFAULT_TERRAIN


class Terrain:
    """
    Définit les caractéristiques d'un type de terrain.
    """

    def __init__(self, name, color) -> None:
        """Initialise le nom et la couleur du terrain."""
        self.name = name
        self.color = color


# Définition des types de terrains
road = Terrain("road", (85, 87, 95))
grass = Terrain("grass", (34, 157, 80))
dirt = Terrain("dirt", (145, 74, 32))
ice = Terrain("ice", (145, 211, 229))
rock = Terrain("grass", (75, 40, 30))


class Block:
    """
    Définit un bloc spécial présent sur une case du circuit.
    """

    def __init__(self, name) -> None:
        """Initialise le nom du bloc."""
        self.name = name


# Définition des blocs du circuit
start1 = Block("start1")
start2 = Block("start2")
checkpoint = Block("checkpoint")
finish = Block("finish")
boost = Block("boost")
void = Block("void")


class RoadTile:
    """Représente une case du circuit."""

    def __init__(self, col: int, row: int, terrain=None, block=None) -> None:
        """Initialise la position, le terrain et le bloc de la case."""
        self.col = col
        self.row = row
        terrains = {
            "road": road,
            "grass": grass,
            "dirt": dirt,
            "ice": ice
        }
        self.terrain = terrain if terrain is not None else terrains[DEFAULT_TERRAIN]
        self.block = block
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Crée ou récupère la surface graphique de la case."""
        if self.sprite is not None and self.sprite.get_size() == (tile_size, tile_size):
            return self.sprite

        surface = pygame.Surface((tile_size, tile_size))
        surface.fill(self.terrain.color)

        self.sprite = surface
        return self.sprite