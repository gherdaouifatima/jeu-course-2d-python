from constants import GameState, GRID_ROWS, GRID_COLS, TILE_SIZE, CAR_MAX_SPEED
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile, Block, grass, road, dirt, ice, start1, start2, boost, void


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None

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

        #affichage du gagnant
        self.laps_to_win = 3
        self.winner = None



    def load_circuit(self) -> None:
        grid = [[RoadTile(col=col_idx, row=row_idx)
                for col_idx in range(GRID_COLS)] for row_idx in range(GRID_ROWS)]
        self.build_track(grid)
        self.place_blocks(grid)
        self.circuit = Circuit(grid=grid)
        self.winner = None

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

        self.spawn_car()

    
    def build_track(self, grid: list[list[RoadTile]]) -> None:
        """
        Définit la disposition des différents terrains
        dans la grille du circuit.
        """

        # Chaque caractère représente une case de la grille.
        layout = [
            "GGGGGGGGGGGGGGGG",
            "GGGGRRRRRRIRGGGG",
            "GGGGRRRRRRRRGGGG",
            "GRRRRGGGGGGGRRRG",
            "GRRRGGGGGGGGRRRG",
            "GRRRGGGGGGGGRDRG",
            "GRRRGGGGGGGGRDRG",
            "GRRRGGGGGGGGRRRG",
            "GGRRRGGGGGGRRRRG",
            "GGRRRIIRRRRRRRGG",
            "GGGRRRRRRRRRRGGG",
            "GGGGGGGGGGGGGGGG"
        ]
        # Association entre chaque lettre du plan et l'objet Terrain correspondant.
        terrains = {
            "G": grass,
            "R": road,
            "D": dirt,
            "I": ice
        }

        # On parcourt chaque ligne du plan
        for row_idx, line in enumerate(layout):
            for col_idx, symbol in enumerate(line):

                # Diviser chaque ancienne case en quatre
                for i in range(2):
                    for j in range(2):
                        row = row_idx * 2 + i
                        col = col_idx * 2 + j

                        grid[row][col].terrain = terrains[symbol]
                        grid[row][col].sprite = None

    
    def place_blocks(self, grid: list[list[RoadTile]]) -> None:
        """
        Placer les blocs sur les cases du circuit
        """
        # Positions de depart : ligne verticale
        grid[1][5].block = start1
        grid[2][5].block = start2
        #points de passage
        grid[3][13].block=Block("checkpoint_0")
        grid[6][1].block=Block("checkpoint_1")
        #bloc d'acceleration
        grid[6][12].block=boost
        #le vide
        grid[5][7].block = void
        grid[5][8].block = void
        grid[5][6].block = void
        grid[6][7].block = void
        grid[6][8].block = void
        grid[6][6].block = void


        blocs = [
            (1, 5, start1),
            (2, 5, start2),
            (3, 13, Block("checkpoint_0")),
            (6, 1, Block("checkpoint_1")),
            (6, 12, boost),
            (9, 6, void)
        ]

        # Placer chaque bloc sur quatre nouvelles cases
        for row, col, bloc in blocs:
            for i in range(2):
                for j in range(2):
                    grid[row * 2 + i][col * 2 + j].block = bloc

    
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
                if self.lap_count >= self.laps_to_win and self.winner is None:
                    self.winner = 1
                return True
            
            elif joueur==2 and self.next_checkpoints2 == self.total_checkpoints:
                self.lap_count2+=1
                #reintialise les checkpoints pour le tour suivant
                self.next_checkpoints2=0
                if self.lap_count2 >= self.laps_to_win and self.winner is None:
                    self.winner = 2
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


    def spawn_car(self) -> None:
        self.car = Car(11, 3)
        self.car2 = Car(11, 5)

    
    def update(self) -> None:
        """
        Mettre à jour les deux voitures et vérifier les blocs du circuit.
        """
        if self.state != GameState.RACING or self.circuit is None:
            return
        
        if self.winner is not None:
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
    