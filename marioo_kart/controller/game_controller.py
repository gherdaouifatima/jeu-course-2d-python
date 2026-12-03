import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

        # Temps de course en millisecondes
        self.temps_course = 0 

        # compte a rebours
        self.temps_decompte = 0

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)


    #gestion des touches selon l'etat du jeu
    def handle_keydown(self, key: int) -> None:

        #recuperer l'etat actuel du jeu
        state = self.model.state

        # Si menu principal
        if state == GameState.MENU:
            self.handle_menu_key(key)

        elif state == GameState.CIRCUIT_SELECTION:
            self.handle_circuit_key(key)

        # Si course  en cours
        elif state == GameState.RACING:

            # Echap permet de mettre le jeu en pause
            if key == pygame.K_ESCAPE:
                # Selectionner REPRENDRE par defaut
                self.view.selection_pause = 0
                self.model.state = GameState.PAUSE

        # Si jeu en pause
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)

        # Si la course est terminee
        elif state == GameState.FINISHED:
            self.handle_finish_key(key)



    # gere les touches du menu avec les fleches
    def handle_menu_key(self, key: int) -> None:

        #chaque apuis sur une fleche bascule sur l'autre bouton
        if key == pygame.K_DOWN or key == pygame.K_UP:

            if self.view.selection == 0:
                self.view.selection = 1

            else:
                self.view.selection = 0

        # Entree : on valide le bouton selectionne
        elif key == pygame.K_RETURN:

            # Si JOUER est selectionne
            if self.view.selection == 0:
                # Ouvrir le menu de selection des circuits avec circuit 1 par defaut
                self.view.selection_circuit = 0
                self.view.selection_retour = False
                self.model.state = GameState.CIRCUIT_SELECTION

            # Si QUITTER est selectionne
            elif self.view.selection == 1:
                self.quit()

        # Echap : on quitte directement le jeu
        elif key == pygame.K_ESCAPE:
            self.quit()


   # Gestion des touches du menu de choix du circuit
    def handle_circuit_key(self, key: int) -> None:

        # Nombre de circuits
        nb = len(self.view.circuits)

        # Chaque appui sur une fleche change la selection
        if key == pygame.K_DOWN or key == pygame.K_UP:

            # Position actuelle dans le menu
            if self.view.selection_retour:
                selection = nb
            else:
                selection = self.view.selection_circuit

            # Passer a l'option suivante ou precedente
            if key == pygame.K_DOWN:
                selection = (selection + 1) % (nb + 1)
            else:
                selection = (selection - 1) % (nb + 1)

            # Verifier si RETOUR est selectionne
            if selection == nb:
                self.view.selection_retour = True
            else:
                self.view.selection_retour = False
                self.view.selection_circuit = selection

        # Entree permet de valider le choix
        elif key == pygame.K_RETURN:
            #choisir retour
            if self.view.selection_retour:
                self.model.state = GameState.MENU
            #choisir jour declenche le chois de cource 
            elif nb > 0:

                # Charger le circuit selectionne
                self.model.load_circuit(self.view.selection_circuit)

                # Lancer le compte a rebours
                self.model.state = GameState.COUNTDOWN
                self.temps_decompte = 0

                # Remettre le chronometre a zero
                self.temps_course = 0
                
                # Selectionner RETOUR par defaut pour la fin de course
                self.view.selection_fin = 0

        # Echap permet de revenir au menu principal
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU


    # gestion des touches du menu pause
    def handle_pause_key(self, key: int) -> None:

        #chaque apuis sur une fleche bascule sur l'autre bouton
        if key == pygame.K_DOWN or key == pygame.K_UP:

            # Si REPRENDRE est selectionne, on passe a QUITTER
            if self.view.selection_pause == 0:
                self.view.selection_pause = 1

            # Sinon, on revient a REPRENDRE
            else:
                self.view.selection_pause = 0

        # Entree permet de valider le choix
        elif key == pygame.K_RETURN:

            # Si REPRENDRE est selectionne
            if self.view.selection_pause == 0:
                self.model.state = GameState.RACING

            # Si QUITTER est selectionne
            elif self.view.selection_pause == 1:
                self.quit()

        # Echap permet de reprendre directement la course
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.RACING


    # Gestion des touches du menu de fin
    def handle_finish_key(self, key: int) -> None:

        # Chaque appui sur une fleche change de bouton
        if key == pygame.K_DOWN or key == pygame.K_UP:

            # Si RETOUR est selectionne, passer a QUITTER
            if self.view.selection_fin == 0:
                self.view.selection_fin = 1

            # Sinon, revenir a RETOUR
            else:
                self.view.selection_fin = 0

        # Entree permet de valider le choix
        elif key == pygame.K_RETURN:

            # Retour au menu principal
            if self.view.selection_fin == 0:
                self.model.state = GameState.MENU

            # Quitter le jeu
            elif self.view.selection_fin == 1:
                self.quit()



    def update(self) -> None:

        # Gestion du compte a rebours
        if self.model.state == GameState.COUNTDOWN:

            # Ajouter le temps ecouler
            self.temps_decompte += self.clock.get_time()

            # Apres 4 secondes, demarrer la course
            if self.temps_decompte >= 4000:
                self.model.state = GameState.RACING

            return


        # Calculer le temps seulement pendant la course
        if self.model.state != GameState.RACING:
            return

        # Ajouter le temps ecoule au chronometre
        self.temps_course += self.clock.get_time()

        # les commandes du joueur 1(ZQSD)
        p1_input = self.input_handler.get_inputs(self.input_handler.joueur1)

        # commandes du joueur 2(les flesh)
        p2_input = self.input_handler.get_inputs(self.input_handler.joueur2)

        # Recuperer la voiture actuelle
        car = self.model.car

        # Appliquer les commandes du joueur 1
        if car is not None:
            self.apply_input(car, p1_input)

        # Recuperer la voiture du joueur 2
        car2 = self.model.car2

        # Appliquer les commandes du joueur 2
        if car2 is not None:
            self.apply_input(car2, p2_input)


        # Mettre a jour les autres elements de la course
        self.model.update()




    def apply_input(self, car, player_input) -> None:

        # Valeurs par defaut
        throttle = 0
        steer_input = 0

        # Acceleration et freinage
        if player_input["accelerate"]:
            throttle = 1
        elif player_input["brake"]:
            throttle = -1

        # Direction de la voiture
        if player_input["left"]:
            steer_input = -1
        elif player_input["right"]:
            steer_input = 1

         # Récupérer le terrain sous la voiture
        #tile = self.model.get_car_tile()
        #terrain_name = tile.terrain.name if tile is not None else "road"

        # Recuperer le terrain sous la voiture concernee
        tile = self.model.circuit.get_tile_at_pixel(car.x, car.y)
        terrain_name = tile.terrain.name if tile is not None else "road"
        # Test de la detection des terrains
        #if car == self.model.car:
            #print(terrain_name, round(car.speed, 2))
                # Test de la vitesse et du derapage
        if car == self.model.car:
            print(terrain_name, round(car.speed, 2), car.is_drifting)

        # Mettre à jour la voiture selon le terrain
        car.update_physics(throttle, steer_input, terrain_name)


    def render(self) -> None:
        self.view.draw(self.model, self.temps_course, self.temps_decompte)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()