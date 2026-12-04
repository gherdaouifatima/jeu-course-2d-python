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
    """Gère le déroulement du jeu et les commandes des joueurs."""
    def __init__(self):
        """Initialise les différents éléments du jeu."""
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

        # Temps de course en millisecondes
        self.temps_course = 0 

        ## Compte à rebours
        self.temps_decompte = 0

    def run(self) -> None:
        """Exécute la boucle principale du jeu."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        """Gère les événements du clavier et la fermeture du jeu."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    # Gestion des touches selon l'état du jeu
    def handle_keydown(self, key: int) -> None:
        """Gère les touches selon l'état du jeu."""
        # Récupérer l'état actuel du jeu
        state = self.model.state

        # Si menu principal
        if state == GameState.MENU:
            self.handle_menu_key(key)

        elif state == GameState.CIRCUIT_SELECTION:
            self.handle_circuit_key(key)

        # Si course en cours
        elif state == GameState.RACING:

            # Échap permet de mettre le jeu en pause
            if key == pygame.K_ESCAPE:
                # Sélectionner REPRENDRE par défaut
                self.view.selection_pause = 0
                self.model.state = GameState.PAUSE

        # Si jeu en pause
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)

        # Si la course est terminée
        elif state == GameState.FINISHED:
            self.handle_finish_key(key)

    # Gère les touches du menu avec les flèches
    def handle_menu_key(self, key: int) -> None:
        """Gère les commandes du menu principal."""
        # Chaque appui sur une flèche bascule sur l'autre bouton
        if key == pygame.K_DOWN or key == pygame.K_UP:

            if self.view.selection == 0:
                self.view.selection = 1

            else:
                self.view.selection = 0

        # Entrée : on valide le bouton sélectionné
        elif key == pygame.K_RETURN:

            # Si JOUER est sélectionné
            if self.view.selection == 0:
                # Ouvrir le menu de sélection des circuits avec circuit 1 par défaut
                self.view.selection_circuit = 0
                self.view.selection_retour = False
                self.model.state = GameState.CIRCUIT_SELECTION

            # Si QUITTER est sélectionné
            elif self.view.selection == 1:
                self.quit()

        # Échap : on quitte directement le jeu
        elif key == pygame.K_ESCAPE:
            self.quit()

    # Gestion des touches du menu de choix du circuit
    def handle_circuit_key(self, key: int) -> None:
        """Gère la sélection du circuit."""
        # Nombre de circuits
        nb = len(self.view.circuits)

        # Chaque appui sur une flèche change la sélection
        if key == pygame.K_DOWN or key == pygame.K_UP:

            # Position actuelle dans le menu
            if self.view.selection_retour:
                selection = nb
            else:
                selection = self.view.selection_circuit

            # Passer à l'option suivante ou précédente
            if key == pygame.K_DOWN:
                selection = (selection + 1) % (nb + 1)
            else:
                selection = (selection - 1) % (nb + 1)

            # Vérifier si RETOUR est sélectionné
            if selection == nb:
                self.view.selection_retour = True
            else:
                self.view.selection_retour = False
                self.view.selection_circuit = selection

        # Entrée permet de valider le choix
        elif key == pygame.K_RETURN:
            # Choisir retour
            if self.view.selection_retour:
                self.model.state = GameState.MENU
            #choisir jouer declenche le chois de cource
            elif nb > 0:

                # Charger le circuit sélectionné
                self.model.load_circuit(self.view.selection_circuit)

                # Lancer le compte à rebours
                self.model.state = GameState.COUNTDOWN
                self.temps_decompte = 0

                # Remettre le chronomètre à zéro
                self.temps_course = 0

                # Sélectionner RETOUR par défaut pour la fin de course
                self.view.selection_fin = 0

        # Échap permet de revenir au menu principal
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    # Gestion des touches du menu pause
    def handle_pause_key(self, key: int) -> None:
        """Gère les commandes du menu pause."""
        # Chaque appui sur une flèche bascule sur l'autre bouton
        if key == pygame.K_DOWN or key == pygame.K_UP:

            # Si REPRENDRE est sélectionné, on passe à QUITTER
            if self.view.selection_pause == 0:
                self.view.selection_pause = 1

            # Sinon, on revient à REPRENDRE
            else:
                self.view.selection_pause = 0

        # Entrée permet de valider le choix
        elif key == pygame.K_RETURN:

            # Si REPRENDRE est sélectionné
            if self.view.selection_pause == 0:
                self.model.state = GameState.RACING

            # Si QUITTER est sélectionné
            elif self.view.selection_pause == 1:
                self.quit()

        # Échap permet de reprendre directement la course
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.RACING

    # Gestion des touches du menu de fin
    def handle_finish_key(self, key: int) -> None:
        """Gère les commandes du menu de fin de course."""
        # Chaque appui sur une flèche change de bouton
        if key == pygame.K_DOWN or key == pygame.K_UP:

            # Si RETOUR est sélectionné, passer à QUITTER
            if self.view.selection_fin == 0:
                self.view.selection_fin = 1

            # Sinon, revenir à RETOUR
            else:
                self.view.selection_fin = 0

        # Entrée permet de valider le choix
        elif key == pygame.K_RETURN:

            # Retour au menu principal
            if self.view.selection_fin == 0:
                self.model.state = GameState.MENU

            # Quitter le jeu
            elif self.view.selection_fin == 1:
                self.quit()

    def update(self) -> None:
        """Met à jour les commandes, le temps et le modèle du jeu."""
        # Gestion du compte à rebours
        if self.model.state == GameState.COUNTDOWN:

            # Ajouter le temps écoulé
            self.temps_decompte += self.clock.get_time()

            # Après 4 secondes, démarrer la course
            if self.temps_decompte >= 4000:
                self.model.state = GameState.RACING

            return

        # Calculer le temps seulement pendant la course
        if self.model.state != GameState.RACING:
            return

        # Ajouter le temps écoulé au chronomètre
        self.temps_course += self.clock.get_time()

        # Les commandes du joueur 1 (ZQSD)
        p1_input = self.input_handler.get_inputs(self.input_handler.joueur1)

        # Commandes du joueur 2 (les flèches)
        p2_input = self.input_handler.get_inputs(self.input_handler.joueur2)

        # Récupérer la voiture actuelle
        car = self.model.car

        # Appliquer les commandes du joueur 1
        if car is not None:
            self.apply_input(car, p1_input)

        # Récupérer la voiture du joueur 2
        car2 = self.model.car2

        # Appliquer les commandes du joueur 2
        if car2 is not None:
            self.apply_input(car2, p2_input)

        # Mettre à jour les autres éléments de la course
        self.model.update()



        def apply_input(self, car, player_input) -> None:

            # Valeurs par défaut
            throttle = 0
            steer_input = 0

            # Accélération et freinage
            if player_input["accelerate"]:
                throttle = 1
            elif player_input["brake"]:
                throttle = -1

            # Direction de la voiture
            if player_input["left"]:
                steer_input = -1
            elif player_input["right"]:
                steer_input = 1

            # Récupérer le terrain sous la voiture concernée
            tile = self.model.circuit.get_tile_at_pixel(car.x, car.y)
            terrain_name = tile.terrain.name if tile is not None else "road"

            # Test de la detection des terrains
            #if car == self.model.car:
                #print(terrain_name, round(car.speed, 2))

            # Mettre à jour la voiture selon le terrain
            car.update_physics(throttle, steer_input, terrain_name)

    def apply_input(self, car, player_input) -> None:
        """Applique les commandes du joueur à sa voiture selon le terrain."""

        # Valeurs par défaut
        throttle = 0
        steer_input = 0

        # Accélération et freinage
        if player_input["accelerate"]:
            throttle = 1
        elif player_input["brake"]:
            throttle = -1

        # Direction de la voiture
        if player_input["left"]:
            steer_input = -1
        elif player_input["right"]:
            steer_input = 1

        # Récupérer le terrain sous la voiture concernée
        tile = self.model.circuit.get_tile_at_pixel(car.x, car.y)
        terrain_name = tile.terrain.name if tile is not None else "road"

        # Mettre à jour la voiture selon le terrain
        car.update_physics(throttle, steer_input, terrain_name)

    def render(self) -> None:
        """Actualise l'affichage du jeu."""
        self.view.draw(self.model, self.temps_course, self.temps_decompte)

    def quit(self) -> None:
        """Arrête le jeu et ferme le programme."""
        self.running = False
        pygame.quit()
        sys.exit()