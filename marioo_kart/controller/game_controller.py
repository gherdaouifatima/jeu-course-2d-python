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

        # Si course  en cours
        elif state == GameState.RACING:

            # Echap permet de mettre le jeu en pause
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.PAUSE

        # Si jeu en pause
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)



    # gere les touches du menu avec les touche (fleches)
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
                self.model.load_circuit()
                self.model.state = GameState.RACING

            # Si QUITTER est selectionne
            elif self.view.selection == 1:
                self.quit()

        # Echap : on quitte directement le jeu
        elif key == pygame.K_ESCAPE:
            self.quit()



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
        if self.model.state != GameState.RACING:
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
