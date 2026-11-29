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

        # Le bouton JOUER est selectionne au debut
        self.selection = 0

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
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
