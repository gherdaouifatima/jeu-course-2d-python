from constants import GameState, GRID_ROWS, GRID_COLS, TILE_SIZE, CAR_MAX_SPEED
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile, Block, grass, road, dirt, ice, start1, start2, boost, void


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        #les checkpoints
        self.total_checkpoints=2
        self.next_checkpoints=0
        #les tours
        self.lap_count=0
        #position du dernier checkpoint validé
        self.last_checkpoint = (2, 3)
        #eviter de declancher le boost ou de compter un tour plusieurs fois lorsque la voiture reste sur la meme case
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = False


    def load_circuit(self) -> None:
        grid = [[RoadTile(col=col_idx, row=row_idx)
                for col_idx in range(GRID_COLS)] for row_idx in range(GRID_ROWS)]
        self.build_track(grid)
        self.place_blocks(grid)
        self.circuit = Circuit(grid=grid)
        self.next_checkpoints = 0
        self.lap_count = 0
        self.last_checkpoint = (2, 3)
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = False
        self.spawn_car()

    
    def build_track(self, grid: list[list[RoadTile]]) -> None:
        """
        Définit la disposition des différents terrains
        dans la grille du circuit.
        """

        # Chaque caractère représente une case de la grille.
        layout = [
            "GGGGGGGGGGGGGGGG",
            "GGGRRRIIIRRRRGGG",
            "GGRRRRDDRRRRRRGG",
            "GRRRRGGGGGGRRRRG",
            "GDRRGGGGGGGGIRRG",
            "GRRRGGGGGGGGRRRG",
            "GRRRGGGGGGGGRRRG",
            "GRRRGGGGGGGGRRRG",
            "GRRRRGGGGGGRRIRG",
            "GGRRRRRRRRRRRRGG",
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

        # On parcourt chaque ligne du plan.
        for row_idx, line in enumerate(layout):

            # On parcourt chaque caractère de cette ligne.
            for col_idx, symbol in enumerate(line):

                # On récupère la case correspondante dans la grille
                # et on lui attribue le terrain indiqué par la lettre.
                grid[row_idx][col_idx].terrain = terrains[symbol]

                # On vide le sprite pour qu'il soit redessiné
                # avec la nouvelle couleur du terrain.
                grid[row_idx][col_idx].sprite = None

    
    def place_blocks(self,grid:list[list[RoadTile]])->None:
        """
        Placer les blocs sur les cases du circuit
        """
        # Positions de depart : ligne verticale
        grid[3][1].block = start1
        grid[3][2].block = start2
        #points de passage
        grid[3][13].block=Block("checkpoint_0")
        grid[6][1].block=Block("checkpoint_1")
        #bloc d'acceleration
        grid[6][12].block=boost
        #le vide
        grid[9][6].block=void

    
    def check_checkpoint(self,tile:RoadTile)->None:
        """
        verifie si le joueur franchit le prochain checkpoint
        """
        if self.next_checkpoints < self.total_checkpoints:
            if tile.block is not None:
                if tile.block.name==f"checkpoint_{self.next_checkpoints}":
                    self.next_checkpoints+=1 #checkpoint validé
                    self.last_checkpoint=(tile.col,tile.row) #memorise sa position



    def check_finish(self,tile:RoadTile)->bool:
        """
        verifie si le joueur valide un tour
        """
        if (tile.col, tile.row) in [(1, 3), (2, 3)]:
            #tour validé si les checkpoints sont franchis
            if self.next_checkpoints == self.total_checkpoints:
                self.lap_count+=1
                #reintialise les checkpoints pour le tour suivant
                self.next_checkpoints=0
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
    

    def teleport_to_checkpoint(self)->None:
        """
        ramene la voiture au dernier checkpoint valide
        """
        if self.car is None:
            return
        #recuperation de la position du dernier checkpoint
        col,row=self.last_checkpoint
        #conversion de la position en pixels
        self.car.x = col * TILE_SIZE + TILE_SIZE // 2
        self.car.y = row * TILE_SIZE + TILE_SIZE // 2
        # Remise à zero de la vitesse
        self.car.vx = 0.0
        self.car.vy = 0.0
        self.car.speed = 0.0
        self.on_boost = False
        self.on_finish = False
        self.has_left_start = True


    def spawn_car(self) -> None:
        self.car = Car(2, 3)

    def update(self) -> None:
        """
        mettre a jour la voiture et verifie les blocs du circuit
        """
        if self.state != GameState.RACING or self.circuit is None:
            return
        if self.car is None:
            return
        #recuperation de la case de la voiture
        tile = self.get_car_tile()
        if tile is None:
            self.teleport_to_checkpoint()
            return
        #verification du bloc de vide
        if self.check_void(tile):
            self.teleport_to_checkpoint()
            return
        # Verification des checkpoints
        self.check_checkpoint(tile)

        # Verification du boost
        if self.check_boost(tile):
            if not self.on_boost:
                self.apply_boost()
            self.on_boost = True
        else:
            self.on_boost = False

        # Verification de la ligne d'arrivee
        if (tile.col, tile.row) in [(1, 3), (2, 3)]:
            if self.has_left_start and not self.on_finish:
                self.check_finish(tile)
            self.on_finish = True
        else:
            self.on_finish = False
            self.has_left_start = True


    def get_car_tile(self)->RoadTile | None:
        """
        recupere la case du circuit sur laquelle se trouve la voiture
        """
        if self.car is None or self.circuit is None:
            return None
        return self.circuit.get_tile_at_pixel(self.car.x,self.car.y) #position de la voiture
    
    def apply_boost(self) -> None:
        """
        Augmente la vitesse de la voiture lorsqu'elle passe sur un bloc boost.
        """
        if self.car is None:
            return

        self.car.speed = min(self.car.speed + 2.0, CAR_MAX_SPEED)
    