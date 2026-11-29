import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        # on ajoute une police plus grande pour le titre du jeu on est passe de 24 a 50
        self.font_titre = pygame.font.SysFont("Arial", 50, bold=True)

        # Le bouton JOUER est selectionne au debut(menu principale)
        self.selection = 0
        # le bouton REPRENDRE est selectionne au debut(menu pause)
        self.selection_pause = 0


    #Affichage selon l'etat du jeu
    def draw(self, model: GameModel) -> None:

        # On efface l'ecran
        self.screen.fill(COLOR_BG)

        # Si  menu principal
        if model.state == GameState.MENU:
            self._draw_menu(model)

        # Si course en cours
        elif model.state == GameState.RACING:
            self._draw_racing(model)

        # Si jeu en pause
        elif model.state == GameState.PAUSE:

            # On affiche le circuit et les voitures
            self._draw_racing(model)

            # On superpose le menu pause par-dessus
            self._draw_pause()

        # On actualise l'affichage
        pygame.display.flip()

    #afficher le menu
    def _draw_menu(self, model: GameModel) -> None:
        #le centre de la fenetre
        cx = WINDOW_WIDTH // 2

        # On affiche le titre avec la grande  police
        title_surf = self.font_titre.render("JEU DE COURSE 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            
            # Si le bouton est selectionne le  texte devient jaune
            if i == self.selection:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            # On affiche le texte avec la couleur choisie
            text_surf = self.font.render(label, True, couleur)

            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))
        
        # Rappel des touche pour les 2 joueur en bas du menu
        texte_j1 = self.font.render(
            "Joueur 1 : Z Q S D", True, COLOR_TEXT)
        texte_j2 = self.font.render(
            "Joueur 2 : Fleches du clavier", True, COLOR_TEXT)
        

        self.screen.blit(
            texte_j1, texte_j1.get_rect(center=(cx, 500)))
        self.screen.blit(
            texte_j2, texte_j2.get_rect(center=(cx, 540)))


    def _draw_racing(self, model: GameModel) -> None:

        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(
                    sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))

        if model.circuit is None:
            return
        surf, rect = model.car.get_rotated_sprite()
        self.screen.blit(surf, rect)


    
   
    # afficher le menu pause
    def _draw_pause(self) -> None:

        #le centre de la fenetre
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2

        # On dessine un panneau sombre au centre
        panneau = pygame.Rect(cx - 220, cy - 170, 440, 340)
        pygame.draw.rect(self.screen, COLOR_PANEL, panneau, border_radius=12)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                         panneau, 2, border_radius=12)

        # On affiche le titre avec grande police
        titre = self.font_titre.render(
            "JEU EN PAUSE", True, COLOR_ACCENT)
        self.screen.blit(
            titre, titre.get_rect(center=(cx, cy - 110)))

        # On invite les joueurs a choisir une option avec une plus petite police
        instruction = self.font.render(
            "Choisissez une option", True, COLOR_TEXT)
        self.screen.blit(
            instruction, instruction.get_rect(center=(cx, cy - 55)))

        # Les boutons
        options = [("REPRENDRE", GameState.RACING),
                   ("QUITTER", None)]

        for i, (label, _) in enumerate(options):

            # Position et taille des boutons
            y = cy + 10 + i * 65
            rect = pygame.Rect(cx - 140, y - 22, 280, 44)

            pygame.draw.rect(self.screen, COLOR_BG, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)

            # Le bouton selectionne devient jaune
            if i == self.selection_pause:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            text_surf = self.font.render(label, True, couleur)
            self.screen.blit(
                text_surf, text_surf.get_rect(center=rect.center))
