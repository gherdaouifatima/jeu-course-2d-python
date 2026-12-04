from constants import (
    GameState,
    GRID_ROWS,
    GRID_COLS,
    TILE_SIZE,
    CAR_MAX_SPEED,
)
from model.car import Car
from model.circuit import Circuit
from model.road_tile import (
    RoadTile,
    Block,
    grass,
    road,
    dirt,
    ice,
    start1,
    start2,
    boost,
    void,
    rock,
)


class GameModel:
    """Gère les données du jeu et la progression des joueurs."""

    def __init__(self):
        """Initialise l'état du jeu et les données des deux joueurs."""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.gagnant: int | None = None

        # Numéro du circuit sélectionné
        self.numero_circuit = 0

        # Les deux voitures
        self.car: Car | None = None
        self.car2: Car | None = None

        self.total_checkpoints = 2

        # Progression du joueur 1
        self.next_checkpoints = 0
        self.lap_count = 0
        self.last_checkpoint = (12, 3)
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = False

        # Progression du joueur 2
        self.next_checkpoints2 = 0
        self.lap_count2 = 0
        self.last_checkpoint2 = (12, 5)
        self.on_boost2 = False
        self.on_finish2 = False
        self.has_left_start2 = False

    def load_circuit(self, numero_circuit=0) -> None:
        """Charge le circuit sélectionné et réinitialise les deux joueurs."""
        self.numero_circuit = numero_circuit

        grid = [
            [RoadTile(col=col_idx, row=row_idx) for col_idx in range(GRID_COLS)]
            for row_idx in range(GRID_ROWS)
        ]

        # Charger le circuit sélectionné
        if numero_circuit == 0:
            self.build_track(grid)
            self.place_blocks(grid)
            self.total_checkpoints = 2
        elif numero_circuit == 1:
            self.build_track_volcano(grid)
            self.place_blocks_volcano(grid)
            self.total_checkpoints = 3

        self.circuit = Circuit(grid=grid)
        self.gagnant = None

        # Réinitialisation du joueur 1
        self.next_checkpoints = 0
        self.lap_count = 0
        self.last_checkpoint = (12, 3)
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = False

        # Réinitialisation du joueur 2
        self.next_checkpoints2 = 0
        self.lap_count2 = 0
        self.last_checkpoint2 = (12, 5)
        self.on_boost2 = False
        self.on_finish2 = False
        self.has_left_start2 = False

        # Placer les voitures selon le circuit
        if numero_circuit == 0:
            self.spawn_car(12, 3, 5)
        elif numero_circuit == 1:
            self.spawn_car(14, 3, 5)
    
    def build_track(self, grid: list[list[RoadTile]]) -> None:
        """Définit la disposition des terrains du circuit."""

        # Chaque caractère représente une case de 32 pixels
        layout = [
            "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
            "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
            "GGGGGGRRRRRRRRRRRIIIIIIRRRGGGGGG",
            "GGGGGRRRRRRRRRRRRIIIIIIRRRRGGGGG",
            "GGGGRRRRRRRRRRRRRRRRRRRRRRRRGGGG",
            "GGGRRRRRRRRRRRRRRRRRRRRRRRRRRGGG",
            "GGGRRRRRRRRGGGGGGGGGGRRRRRRRRRGG",
            "GGRRRRRRRRGGGGGGGGGGGGRRRRRRRRGG",
            "GGRDDRRRRGGGGGGGGGGGGGRRRRRRRRGG",
            "GGRDDDRRGGGGGGGGGGGGGGRRRRRRRRGG",
            "GGRDDDRRGGGGGGGGGGGGGGRRRRRRRRGG",
            "GGRDDRRRGGGGGGGGGGGGGGRRRRRRRRGG",
            "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
            "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
            "GGRRRRIIGGGGGGGGGGGGGGRRRRRDDRGG",
            "GGRRRIIIRGGGGGGGGGGGGGRRRRDDDRGG",
            "GGGRRRIIIRGGGGGGGGGGGGRRRRDDDRGG",
            "GGGGRRRRIIRGGGGGGGGGGRRRRRRDDRGG",
            "GGGGRRRRRRRRRRRRRRRRRRRRRRRRRGGG",
            "GGGGGRRRRRRRRRRRRRRRRRRRRRRRGGGG",
            "GGGGGRRRRRRRRRDDDDDDRRRRRRRGGGGG",
            "GGGGGGRRRRRRRRDDDDDDRRRRRRGGGGGG",
            "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
            "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG"
        ]

        # Association des lettres aux terrains
        terrains = {
            "G": grass,
            "R": road,
            "D": dirt,
            "I": ice
        }

        # Remplissage de la grille
        for row_idx, line in enumerate(layout):
            for col_idx, symbol in enumerate(line):
                grid[row_idx][col_idx].terrain = terrains[symbol]
                grid[row_idx][col_idx].sprite = None

    def build_track_volcano(self, grid: list[list[RoadTile]]) -> None:
        """Définit la disposition des terrains du circuit volcanique."""

        # Chaque caractère représente une case de 32 pixels
        layout = [
            "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
            "BBBBRRRBBBBBBBBBBBBBBBBBBBBBBBBB",
            "BBBRRRRRRBBBBBRRRRRRRBBBBBBBBBBB",
            "BBRRRRRRRRRRRRRRRRRRRRRRBBBBBBBB",
            "BBRRRRRRRRRRRRRRRRRRRRRRRRBBBBBB",
            "BRRRRRBBRRRRRRRRRRRRRRRRRRRRBBBB",
            "BRRRRBBBBBBBBBBBBBBBBBRRRRRRRBBB",
            "BRRRRBBBBBBBBBBBBBBBBBBBBRRRRRBB",
            "BRRRRBBBBBBBBBBBBBBBBBBBBBRRRRBB",
            "BBRRRRBBBBBBBBBBBBBBBBBBBBRRRRBB",
            "BBRRRRBBBBBBBBBBBBBBBRRRRRRRRRBB",
            "BBRRRRBBBBBBBBBBBBBRRRRRRRRRRBBB",
            "BRRRRBBBBBBBBBBBBBRRRRRRRRRBBBBB",
            "BRRRRBBBBBBBBBBBBBRRRRRBBBBBBBBB",
            "BRRRRBBBBBBBBBBBBBBRRRRRRBBBBBBB",
            "BRRRRBBBBBBBBBBBBBBBBRRRRRRBBBBB",
            "BRRRRRBBBBBBBBBBBBBBBBBRRRRRBBBB",
            "BBRRRRRRRBBBBBBBBBBBBBBRRRRRBBBB",
            "BBBRRRRRRRRRBBBBBBBBBRRRRRRBBBBB",
            "BBBBBRRRRRRRRRBBBBBRRRRRRRBBBBBB",
            "BBBBBBBBRRRRRRRRRRRRRRRRBBBBBBBB",
            "BBBBBBBBBBRRRRRRRRRRRRBBBBBBBBBB",
            "BBBBBBBBBBBBBRRRRRRRBBBBBBBBBBBB",
            "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB"
        ]

        # Association des lettres aux terrains
        terrains = {
            "B": rock,
            "R": road,
            "D": dirt
        }

        # Remplissage de la grille
        for row_idx, line in enumerate(layout):
            for col_idx, symbol in enumerate(line):
                grid[row_idx][col_idx].terrain = terrains[symbol]
                grid[row_idx][col_idx].sprite = None

        # Zones de terre sur la route
        zones_terre = [
            # Virage supérieur gauche
            (2, 4), (2, 5),
            (3, 3), (3, 4), (3, 5),

            # Virage supérieur droit
            (6, 25), (6, 26),
            (7, 26), (7, 27),

            # Virage inférieur droit
            (18, 22), (18, 23),
            (19, 21), (19, 22)
        ]

        # Remplacer la route par de la terre
        for row, col in zones_terre:
            if grid[row][col].terrain == road:
                grid[row][col].terrain = dirt
                grid[row][col].sprite = None

    def place_blocks_volcano(self, grid: list[list[RoadTile]]) -> None:
        """Place les blocs du circuit volcanique."""

        blocs = [
            # Départ et arrivée
            (2, 14, start1),
            (4, 14, start2),

            # Checkpoint 0 à droite
            (8, 26, Block("checkpoint_0")),
            (8, 28, Block("checkpoint_0")),

            # Checkpoint 1 en bas
            (20, 17, Block("checkpoint_1")),
            (22, 17, Block("checkpoint_1")),

            # Checkpoint 2 à gauche
            (12, 2, Block("checkpoint_2")),
            (12, 4, Block("checkpoint_2")),

            # Boosts
            (14, 22, boost),
            (10, 2, boost),

            # Premier lac de lave
            (8, 6, void),
            (8, 8, void),
            (10, 8, void),

            # Deuxième lac de lave
            (14, 12, void),
            (14, 14, void),
            (16, 12, void),

            # Flaques de lave
            (12, 18, void),
            (18, 4, void),
            (16, 8, void),
            (20, 10, void)
        ]

        # Chaque bloc occupe quatre cases
        for row, col, bloc in blocs:
            for i in range(2):
                for j in range(2):
                    grid[row + i][col + j].block = bloc

        # Compléter la détection des checkpoints latéraux
        for row in range(8, 10):
            grid[row][25].block = Block("checkpoint_0")

        for row in range(12, 14):
            grid[row][1].block = Block("checkpoint_2")

    def place_blocks(self, grid: list[list[RoadTile]]) -> None:
        """Place les blocs sur les cases du circuit."""

        blocs = [
            (2, 12, start1),
            (4, 12, start2),
            (7, 22, Block("checkpoint_0")),
            (7, 24, Block("checkpoint_0")),
            (7, 26, Block("checkpoint_0")),
            (7, 28, Block("checkpoint_0")),
            (12, 2, Block("checkpoint_1")),
            (12, 4, Block("checkpoint_1")),
            (12, 6, Block("checkpoint_1")),
            (12, 24, boost),
            (10, 14, void),
            (10, 16, void),
            (12, 14, void),
            (12, 16, void),
            (13, 14, void),
            (13, 16, void),
            (12, 12, void),
            (13, 12, void),
            (10, 12, void),
            (8, 14, void),
            (8, 16, void),
            (8, 12, void),
            (6, 6, void)
        ]

        # Chaque bloc occupe quatre cases
        for row, col, bloc in blocs:
            for i in range(2):
                for j in range(2):
                    grid[row + i][col + j].block = bloc     
    
    def check_checkpoint(self, tile: RoadTile, joueur: int) -> None:
        """Vérifie si les joueurs franchissent le prochain checkpoint."""

        if joueur == 1:
            if self.next_checkpoints < self.total_checkpoints:
                if tile.block is not None:
                    if tile.block.name == f"checkpoint_{self.next_checkpoints}":
                        self.next_checkpoints += 1  # Checkpoint validé
                        self.last_checkpoint = (tile.col, tile.row)  # Mémorise sa position

        if joueur == 2:
            if self.next_checkpoints2 < self.total_checkpoints:
                if tile.block is not None:
                    if tile.block.name == f"checkpoint_{self.next_checkpoints2}":
                        self.next_checkpoints2 += 1  # Checkpoint validé
                        self.last_checkpoint2 = (tile.col, tile.row)  # Mémorise sa position

    def check_finish(self, tile: RoadTile, joueur: int) -> bool:
        """Vérifie si les joueurs valident un tour."""

        if tile.block is not None and tile.block.name in ("start1", "start2"):
            # Tour validé si les checkpoints sont franchis
            if joueur == 1 and self.next_checkpoints == self.total_checkpoints:
                self.lap_count += 1

                # Réinitialise les checkpoints pour le tour suivant
                self.next_checkpoints = 0

                # Vérifier si le joueur a terminé les 3 tours
                if self.lap_count >= 3:
                    self.gagnant = 1
                    self.state = GameState.FINISHED

                return True

            elif joueur == 2 and self.next_checkpoints2 == self.total_checkpoints:
                self.lap_count2 += 1

                # Réinitialise les checkpoints pour le tour suivant
                self.next_checkpoints2 = 0

                # Vérifier si le joueur a terminé les 3 tours
                if self.lap_count2 >= 3:
                    self.gagnant = 2
                    self.state = GameState.FINISHED

                return True

        return False

    def check_boost(self, tile: RoadTile) -> bool:
        """Vérifie si la case contient un bloc de boost."""

        if tile.block is not None and tile.block.name == "boost":
            return True
        return False   

    def check_void(self, tile: RoadTile) -> bool:
        """Vérifie si la case contient un bloc de vide."""

        if tile.block is not None and tile.block.name == "void":
            return True
        return False   

    def teleport_to_checkpoint(self, joueur: int) -> None:
        """Ramène la voiture au dernier checkpoint validé."""

        # Joueur 1
        if joueur == 1:
            car = self.car
            col, row = self.last_checkpoint
            self.on_boost = False
            self.on_finish = False
            self.has_left_start = True
        elif joueur == 2:
            car = self.car2
            col, row = self.last_checkpoint2
            self.on_boost2 = False
            self.on_finish2 = False
            self.has_left_start2 = True
        else:
            return

        if car is None:
            return

        car.x = col * TILE_SIZE + TILE_SIZE // 2
        car.y = row * TILE_SIZE + TILE_SIZE // 2
        car.vx = 0.0
        car.vy = 0.0
        car.speed = 0.0

    def spawn_car(self, col=12, row1=3, row2=5) -> None:
        """Crée les deux voitures à leurs positions de départ."""

        self.car = Car(col, row1)
        self.car2 = Car(col, row2, couleur=(50, 100, 220))

        # Mémoriser les positions de départ
        self.last_checkpoint = (col, row1)
        self.last_checkpoint2 = (col, row2)
    
    def update(self) -> None:
        """Met à jour les deux voitures et vérifie les blocs du circuit."""

        if self.state != GameState.RACING or self.circuit is None:
            return

        # Mise à jour du joueur 1
        self.update_player(self.car, 1)

        # Si le joueur 1 a gagné, arrêter la mise à jour
        if self.state == GameState.FINISHED:
            return

        # Mise à jour du joueur 2
        self.update_player(self.car2, 2)

    def update_player(self, car: Car | None, joueur: int) -> None:
        """Vérifie les blocs du circuit et la progression du joueur."""

        if car is None:
            return

        # Récupération de la case de la voiture
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is None:
            self.teleport_to_checkpoint(joueur)
            return

        # Vérification du bloc vide
        if self.check_void(tile):
            self.teleport_to_checkpoint(joueur)
            return

        # Vérification des checkpoints
        self.check_checkpoint(tile, joueur)

        # Gestion du boost et de la ligne d'arrivée
        if joueur == 1:
            if self.check_boost(tile):
                if not self.on_boost:
                    self.apply_boost(car)
                self.on_boost = True
            else:
                self.on_boost = False

            if tile.block is not None and tile.block.name in ("start1", "start2"):
                if self.has_left_start and not self.on_finish:
                    self.check_finish(tile, 1)
                self.on_finish = True
            else:
                self.on_finish = False
                self.has_left_start = True

        elif joueur == 2:
            if self.check_boost(tile):
                if not self.on_boost2:
                    self.apply_boost(car)
                self.on_boost2 = True
            else:
                self.on_boost2 = False

            if tile.block is not None and tile.block.name in ("start1", "start2"):
                if self.has_left_start2 and not self.on_finish2:
                    self.check_finish(tile, 2)
                self.on_finish2 = True
            else:
                self.on_finish2 = False
                self.has_left_start2 = True

    def get_car_tile(self) -> RoadTile | None:
        """Récupère la case du circuit sur laquelle se trouve la voiture."""

        if self.car is None or self.circuit is None:
            return None

        return self.circuit.get_tile_at_pixel(self.car.x, self.car.y)  # Position de la voiture   

    def apply_boost(self, car: Car | None) -> None:
        """Augmente la vitesse de la voiture lorsqu'elle passe sur un bloc boost."""

        if car is None:
            return

        if car.speed > 0:
            nouvelle_vitesse = min(car.speed + 5.0, CAR_MAX_SPEED)
            coefficient = nouvelle_vitesse / car.speed

            # Augmenter les composantes de la vitesse
            car.vx *= coefficient
            car.vy *= coefficient
            car.speed = nouvelle_vitesse