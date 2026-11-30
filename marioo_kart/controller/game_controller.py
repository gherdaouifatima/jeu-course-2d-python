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
                self.model.state = GameState.PAUSE

        # Si jeu en pause
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)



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
                self.model.load_circuit()
                self.model.state = GameState.RACING
                # Remettre le chronometre a zero
                self.temps_course = 0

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



    def update(self) -> None:


        # Calculer le temps seulement pendant la course
        if self.model.state == GameState.RACING:
            self.temps_course += self.clock.get_time()
            return

        # les commandes du joueur 1(ZQSD)
        p1_input = self.input_handler.get_inputs(self.input_handler.joueur1)

        # commandes du joueur 2(les flesh)

        p2_input = self.input_handler.get_inputs(self.input_handler.joueur2)
        car = self.model.car
        self.apply_input(car, p1_input)
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        if player_input['accelerate']:
            car.accelerate()

    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
