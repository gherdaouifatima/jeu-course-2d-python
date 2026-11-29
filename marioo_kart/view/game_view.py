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

        # Liste provisoire des circuits
        self.circuits = ["Circuit 1"]
        # Circuit selectionne par defaut
        self.selection_circuit = 0
        # False = circuit selectionne, True = bouton RETOUR
        self.selection_retour = False   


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
        #chois du circuit
        elif model.state == GameState.CIRCUIT_SELECTION:
            self._draw_circuit_selection()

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

        # Centre de la fenetre
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2

        # Panneau plus petit au centre
        panneau = pygame.Rect(cx - 170, cy - 140, 340, 280)

        pygame.draw.rect(
            self.screen, COLOR_PANEL, panneau, border_radius=12
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER,
            panneau, 2, border_radius=12
        )

        # Titre du menu pause en grand
        titre = self.font.render(
            "JEU EN PAUSE", True, COLOR_ACCENT
        )
        self.screen.blit(
            titre, titre.get_rect(center=(cx, cy - 95))
        )

        # Petite phrase pour demander le choix
        instruction = self.font.render(
            "Choisissez une option", True, COLOR_TEXT
        )
        self.screen.blit(
            instruction, instruction.get_rect(center=(cx, cy - 50))
        )

        # Les boutons du menu
        options = [
            ("REPRENDRE", GameState.RACING),
            ("QUITTER", None)
        ]

        for i, (label, _) in enumerate(options):

            # Position et taille des petits boutons
            y = cy + 10 + i * 55
            rect = pygame.Rect(cx - 100, y - 20, 200, 40)

            pygame.draw.rect(
                self.screen, COLOR_BG, rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER,
                rect, 2, border_radius=8
            )

            # Le bouton selectionne devient jaune
            if i == self.selection_pause:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            # Afficher le texte du bouton
            text_surf = self.font.render(label, True, couleur)
            self.screen.blit(
                text_surf, text_surf.get_rect(center=rect.center)
            )



    def _draw_circuit_selection(self) -> None:

        cx = WINDOW_WIDTH // 2

        # Titre du menu
        titre = self.font_titre.render(
            "CHOIX DU CIRCUIT", True, COLOR_ACCENT
        )
        self.screen.blit(
            titre, titre.get_rect(center=(cx, 100))
        )

        # Taille des images des circuits
        taille = 160
        espace = 35
        nb_colonnes = 4

        # Affichage des circuits
        for i, nom in enumerate(self.circuits):

            # Position du circuit dans le menu
            colonne = i % nb_colonnes
            ligne = i // nb_colonnes

            # Position des image des circuit
            x = 130 + colonne * (taille + espace)
            y = 200 + ligne * 230

            carre = pygame.Rect(x, y, taille, taille)

            # Couleur du circuit selectionne
            if i == self.selection_circuit and not self.selection_retour:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_PANEL_BORDER

            # Fond et bordure du carre
            pygame.draw.rect(
                self.screen, COLOR_PANEL, carre, border_radius=8
            )
            pygame.draw.rect(
                self.screen, couleur, carre, 3, border_radius=8
            )

            # Nom sous l'image
            texte = self.font.render(nom, True, couleur)
            self.screen.blit(
                texte, texte.get_rect(center=(x + taille // 2, y + taille + 25))
            )

        # Petit bouton RETOUR en bas du menu
        bouton = pygame.Rect(cx - 75, WINDOW_HEIGHT - 100, 150, 40)

        pygame.draw.rect(
            self.screen, COLOR_PANEL, bouton, border_radius=8
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER, bouton, 2, border_radius=8
        )

        # Couleur du bouton RETOUR
        if self.selection_retour:
            couleur = COLOR_ACCENT
        else:
            couleur = COLOR_TEXT

        texte = self.font.render("RETOUR", True, couleur)
        self.screen.blit(
            texte, texte.get_rect(center=bouton.center)
        )
