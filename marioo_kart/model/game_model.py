from constants import GameState, GRID_ROWS, GRID_COLS, TILE_SIZE, CAR_MAX_SPEED
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile, Block, grass, road, dirt, ice, start1, start2, boost, void,rock


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        # Numero du circuit selectionne
        self.numero_circuit = 0

        # Les deux voitures
        self.car: Car | None = None
        self.car2: Car | None = None

        self.total_checkpoints = 2

        # Progression du joueur 1
        self.next_checkpoints = 0
        self.lap_count = 0
        self.last_checkpoint = (11, 3)
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = False

        # Progression du joueur 2
        self.next_checkpoints2 = 0
        self.lap_count2 = 0
        self.last_checkpoint2 = (11, 5)
        self.on_boost2 = False
        self.on_finish2 = False
        self.has_left_start2 = False



    def load_circuit(self, numero_circuit=0) -> None:

        self.numero_circuit = numero_circuit

        grid = [[RoadTile(col=col_idx, row=row_idx)
                for col_idx in range(GRID_COLS)] for row_idx in range(GRID_ROWS)]
        # Charger le circuit selectionne
        if numero_circuit == 0:
            self.build_track(grid)
            self.place_blocks(grid)
            self.total_checkpoints = 2

        elif numero_circuit == 1:
            self.build_track_volcano(grid)
            self.place_blocks_volcano(grid)
            self.total_checkpoints = 3

        self.circuit = Circuit(grid=grid)

        # Réinitialisation du joueur 1
        self.next_checkpoints = 0
        self.lap_count = 0
        self.last_checkpoint = (11, 3)
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = False

        # Réinitialisation du joueur 2
        self.next_checkpoints2 = 0
        self.lap_count2 = 0
        self.last_checkpoint2 = (11, 5)
        self.on_boost2 = False
        self.on_finish2 = False
        self.has_left_start2 = False

        self.spawn_car(numero_circuit)

    
    def build_track(self, grid: list[list[RoadTile]]) -> None:
        """
        Définit la disposition des terrains du circuit.
        """

        # Chaque caractère représente une case de 32 pixels
        layout = [
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGRRRRRRIIIIIIRRRRRRRRGGGGGG",
        "GGGGGRRRRRRRIIIIIIRRRRRRRRRGGGGG",
        "GGGGRRRRRRRRDDDDRRRRRRRRRRRRGGGG",
        "GGGRRRRRRRRRDDDDRRRRRRRRRRRRRGGG",
        "GGGRRRRRRRRGGGGGGGGGGRRRRRRRRRGG",
        "GGRRRRRRRRGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRRGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRGGGGGGGGGGGGGGRRRRRRRRGG",
        "GGRRRRRRRGGGGGGGGGGGGGRRRRRRRRGG",
        "GGGRRRRRRRGGGGGGGGGGGGRRRRRRRRGG",
        "GGGGRRRRRRRGGGGGGGGGGRRRRRRRRRGG",
        "GGGGRRRRRRRRRRRRRRRRRRRRRRRRRGGG",
        "GGGGGRRRRRRRRRRRRRRRRRRRRRRRGGGG",
        "GGGGGRRRRRRRRRRRRRRRRRRRRRRGGGGG",
        "GGGGGGRRRRRRRRRRRRRRRRRRRRGGGGGG",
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
        """
        Définit la disposition des terrains du circuit volcanique.
        """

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
            # Virage superieur gauche
            (2, 4), (2, 5),
            (3, 3), (3, 4), (3, 5),

            # Virage superieur droit
            (6, 25), (6, 26),
            (7, 26), (7, 27),

            # Virage inferieur droit
            (18, 22), (18, 23),
            (19, 21), (19, 22)
        ]

        # Remplacer la route par de la terre
        for row, col in zones_terre:
            if grid[row][col].terrain == road:
                grid[row][col].terrain = dirt
                grid[row][col].sprite = None

    def place_blocks(self, grid: list[list[RoadTile]]) -> None:
        """
        Placer les blocs sur les cases du circuit
        """

        blocs = [
            (2, 10, start1),
            (4, 10, start2),
            (6, 26, Block("checkpoint_0")),
            (12, 2, Block("checkpoint_1")),
            (12, 24, boost),
            (18, 12, void)
        ]

        # Chaque bloc occupe quatre cases
        for row, col, bloc in blocs:
            for i in range(2):
                for j in range(2):
                    grid[row + i][col + j].block = bloc

    def place_blocks_volcano(self, grid: list[list[RoadTile]]) -> None:

        """
        Placer les lacs de lave du circuit volcanique.
        """
        blocs = [
            # Depart et arrivee
            (2, 14, start1),
            (4, 14, start2),

            # Boosts
            (15, 23, boost),
            (10, 3, boost)
        ]
        # Chaque bloc occupe quatre cases
        for row, col, bloc in blocs:
            for i in range(2):
                for j in range(2):
                    grid[row + i][col + j].block = bloc

        # Premier checkpoint a droite
        for col in range(26, 30):
            grid[8][col].block = Block("checkpoint_0")

        # Deuxieme checkpoint en bas
        for row in range(20, 23):
            grid[row][18].block = Block("checkpoint_1")

        # Troisieme checkpoint a gauche
        for col in range(1, 5):
            grid[13][col].block = Block("checkpoint_2")
            
        lave = [
            # Premier lac de lave
            (8, 7), (8, 8), (8, 9),
            (9, 6), (9, 7), (9, 8), (9, 9), (9, 10),
            (10, 7), (10, 8), (10, 9),
            (11, 8),

            # Deuxieme lac de lave
            (14, 12), (14, 13), (14, 14),
            (15, 11), (15, 12), (15, 13), (15, 14), (15, 15),
            (16, 12), (16, 13), (16, 14),
            (17, 13),

            # Flaques de lave sur la route
            (7, 2), (8, 2),
            (13, 19), (13, 20),

            # Flaques de lave pour le zigzag
            (17, 4), (18, 4),
            (18, 8), (18, 9),
            (22, 14), (22, 15)
        ]

        # Placer les cases de lave²
        for row, col in lave:
            grid[row][col].block = void
    def check_checkpoint(self,tile:RoadTile,joueur: int)->None:
        """
        verifie si les joueurs franchissent le prochain checkpoint
        """
        if joueur == 1:
            if self.next_checkpoints < self.total_checkpoints:
                if tile.block is not None:
                    if tile.block.name==f"checkpoint_{self.next_checkpoints}":
                        self.next_checkpoints+=1 #checkpoint validé
                        self.last_checkpoint=(tile.col,tile.row) #memorise sa position

        if joueur == 2:
            if self.next_checkpoints2 < self.total_checkpoints:
                if tile.block is not None:
                    if tile.block.name==f"checkpoint_{self.next_checkpoints2}":
                        self.next_checkpoints2+=1 #checkpoint validé
                        self.last_checkpoint2=(tile.col,tile.row) #memorise sa position



    def check_finish(self,tile:RoadTile,joueur: int)->bool:
        """
        verifie si les joueurs valident un tour
        """
        if tile.block is not None and tile.block.name in ("start1", "start2"):
            #tour validé si les checkpoints sont franchis
            if joueur==1 and self.next_checkpoints == self.total_checkpoints:
                self.lap_count+=1
                #reintialise les checkpoints pour le tour suivant
                self.next_checkpoints=0
                return True
            
            elif joueur==2 and self.next_checkpoints2 == self.total_checkpoints:
                self.lap_count2+=1
                #reintialise les checkpoints pour le tour suivant
                self.next_checkpoints2=0
                return True
        return False
    

    def check_boost(self,tile:RoadTile)->bool:
        """
        verifie si la case contient un bloc de boost
        """
        if tile.block is not None and tile.block.name=="boost":
            return True
        return False
    
    def check_void(self,tile:RoadTile)->bool:
        """
        verifie si la case contient un bloc de vide
        """
        if tile.block is not None and tile.block.name=="void":
            return True
        return False
    

    def teleport_to_checkpoint(self,joueur:int)->None:
        """
        ramene la voiture au dernier checkpoint valide
        """
        #joueur 1
        if joueur==1:
            car=self.car
            col,row=self.last_checkpoint
            self.on_boost=False
            self.on_finish=False
            self.has_left_start=True
        elif joueur==2:
            car=self.car2
            col,row=self.last_checkpoint2
            self.on_boost2=False
            self.on_finish2=False
            self.has_left_start2=True   
        else:
            return 

        if car is None:
            return
        car.x = col * TILE_SIZE + TILE_SIZE // 2
        car.y = row * TILE_SIZE + TILE_SIZE // 2
        car.vx = 0.0
        car.vy = 0.0
        car.speed = 0.0


    def spawn_car(self, numero_circuit=0) -> None:

        # Circuit 1
        if numero_circuit == 0:
            self.car = Car(11, 3)
            self.car2 = Car(11, 5)

            self.last_checkpoint = (11, 3)
            self.last_checkpoint2 = (11, 5)

        # Circuit volcanique
        elif numero_circuit == 1:
            self.car = Car(15, 3)
            self.car2 = Car(15, 5)

            self.last_checkpoint = (15, 3)
            self.last_checkpoint2 = (15, 5)

    
    def update(self) -> None:
        """
        Mettre à jour les deux voitures et vérifier les blocs du circuit.
        """
        if self.state != GameState.RACING or self.circuit is None:
            return

        # Mise à jour du joueur 1
        self.update_player(self.car, 1)

        # Mise à jour du joueur 2
        self.update_player(self.car2, 2)


    def update_player(self, car: Car | None, joueur: int) -> None:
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



    def get_car_tile(self)->RoadTile | None:
        """
        recupere la case du circuit sur laquelle se trouve la voiture
        """
        if self.car is None or self.circuit is None:
            return None
        return self.circuit.get_tile_at_pixel(self.car.x,self.car.y) #position de la voiture
    
    def apply_boost(self, car: Car | None) -> None:
        """
        Augmente la vitesse de la voiture lorsqu'elle passe sur un bloc boost.
        """
        if car is None:
            return

        car.speed = min(car.speed + 2.0, CAR_MAX_SPEED)
    