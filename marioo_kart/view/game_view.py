import pygame
import pygame.gfxdraw
import math
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL,
    COLOR_PANEL_BORDER, GRID_ROWS, GRID_COLS,
    GameState
)
from model.game_model import GameModel
from model.road_tile import RoadTile, grass, road, rock


class GameView:
    """Gère l'affichage du jeu et des différents menus."""

    def __init__(self, screen: pygame.Surface):
        """Initialise les éléments graphiques et les sélections des menus."""
        self.screen = screen

        # Police d'écriture
        self.font = pygame.font.SysFont("Arial", 24)

        # On ajoute une police plus grande pour le titre du jeu, on est passé de 24 à 50
        self.font_titre = pygame.font.SysFont("Arial", 50, bold=True)

        # Police pour les informations de course
        self.font_course = pygame.font.SysFont("Arial", 22, bold=True)

        # Le bouton JOUER est sélectionné au début (menu principal)
        self.selection = 0

        # Le bouton REPRENDRE est sélectionné au début (menu pause)
        self.selection_pause = 0

        # Liste des circuits
        self.circuits = ["Circuit 1", "Circuit 2"]

        # Circuit sélectionné par défaut
        self.selection_circuit = 0

        # False = circuit sélectionné, True = bouton RETOUR
        self.selection_retour = False

        # Le bouton RETOUR est sélectionné au début dans le menu de la fin
        self.selection_fin = 0

        # Petite police pour les boutons du menu de fin
        self.font_bouton_fin = pygame.font.SysFont("Arial", 17)

        # Grande police pour le compte à rebours
        self.font_decompte = pygame.font.SysFont("Arial", 100, bold=True)

        # Sauvegarde de l'aperçu du circuit
        self.apercu_circuit = None
        self.ancien_circuit = None

    # Affichage selon l'état du jeu
    def draw(self, model: GameModel, temps_course=0, temps_decompte=0) -> None:
        """Affiche les différents éléments du jeu selon son état."""

        # On efface l'écran
        self.screen.fill(COLOR_BG)

        # Si menu principal
        if model.state == GameState.MENU:
            self._draw_menu()

        # Si course en cours
        elif model.state == GameState.RACING:
            self._draw_racing(model, temps_course)

        # Si jeu en pause
        elif model.state == GameState.PAUSE:

            # On affiche le circuit et les voitures
            self._draw_racing(model, temps_course)

            # On superpose le menu pause par-dessus
            self._draw_pause()

        # Choix du circuit
        elif model.state == GameState.CIRCUIT_SELECTION:
            self._draw_circuit_selection()

        # Si la course est terminée
        elif model.state == GameState.FINISHED:

            # Afficher le circuit derrière la fenêtre
            self._draw_racing(model, temps_course)

            # Afficher la fenêtre de fin
            self._draw_finish(model.gagnant, temps_course)

        # Si le compte à rebours est en cours
        elif model.state == GameState.COUNTDOWN:

            # Afficher le circuit et les voitures
            self._draw_racing(model, temps_course)

            # Afficher le chiffre au centre
            self._draw_countdown(temps_decompte)

        # On actualise l'affichage
        pygame.display.flip()

    # Afficher le menu
    def _draw_menu(self) -> None:
        """Affiche le menu principal et les commandes des joueurs."""

        # Le centre de la fenêtre
        cx = WINDOW_WIDTH // 2

        # On affiche le titre avec la grande police
        title_surf = self.font_titre.render("JEU DE COURSE 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = ["JOUER (Enter)", "QUITTER (Escape)"]

        for i, label in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)

            # Si le bouton est sélectionné, le texte devient jaune
            if i == self.selection:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            # On affiche le texte avec la couleur choisie
            text_surf = self.font.render(label, True, couleur)

            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

        # Rappel des touches pour les 2 joueurs en bas du menu
        texte_j1 = self.font.render(
            "Joueur 1 : Z Q S D", True, COLOR_TEXT)
        texte_j2 = self.font.render(
            "Joueur 2 : Flèches du clavier", True, COLOR_TEXT)

        self.screen.blit(
            texte_j1, texte_j1.get_rect(center=(cx, 500)))
        self.screen.blit(
            texte_j2, texte_j2.get_rect(center=(cx, 540)))

    def _draw_racing(self, model: GameModel, temps_course=0) -> None:
        """Affiche le circuit, les voitures et les informations de course."""

        if model.circuit is None:
            return

        # Afficher le circuit sélectionné
        self._draw_smooth_track(model.circuit.grid, model.numero_circuit)

        # Afficher les blocs par-dessus les terrains
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                self._draw_block(tile, x, y, model.circuit.grid, model.numero_circuit)

        # Afficher la voiture
        if model.car is not None:
            # Faire tourner l'image selon l'angle de la voiture
            surf, rect = model.car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        # Afficher la voiture du joueur 2
        if model.car2 is not None:
            surf, rect = model.car2.get_rotated_sprite()
            self.screen.blit(surf, rect)

        # Afficher les informations au-dessus du circuit
        self._draw_race_info(model, temps_course)
   
    # Afficher les informations pendant la course
    def _draw_race_info(self, model: GameModel, temps_course) -> None:
        """Affiche les tours, les vitesses des joueurs et le chronomètre."""

        # Récupérer les informations du joueur 1
        tours_j1 = model.lap_count

        if model.car is not None:
            vitesse_j1 = model.car.speed
        else:
            vitesse_j1 = 0

        # Récupérer les informations du joueur 2
        tours_j2 = model.lap_count2

        if model.car2 is not None:
            vitesse_j2 = model.car2.speed
        else:
            vitesse_j2 = 0

        # Convertir les millisecondes en minutes et secondes
        secondes = temps_course // 1000
        minutes = secondes // 60
        secondes = secondes % 60

        temps = f"{minutes:02}:{secondes:02}"

        # Joueur 1 en haut à gauche
        nom_j1 = self.font_course.render("JOUEUR 1", True, COLOR_ACCENT)
        tours_1 = self.font.render(f"Tours : {tours_j1}/3", True, COLOR_TEXT)
        vitesse_1 = self.font.render(f"{vitesse_j1:.1f} px/image", True, COLOR_TEXT)

        self.screen.blit(nom_j1, (20, 20))
        self.screen.blit(tours_1, (20, 50))
        self.screen.blit(vitesse_1, (20, 80))

        # Joueur 2 en haut à droite
        nom_j2 = self.font_course.render("JOUEUR 2", True, COLOR_ACCENT)
        tours_2 = self.font.render(f"Tours : {tours_j2}/3", True, COLOR_TEXT)
        vitesse_2 = self.font.render(f"{vitesse_j2:.1f} px/image", True, COLOR_TEXT)

        x = WINDOW_WIDTH - 20

        self.screen.blit(nom_j2, nom_j2.get_rect(topright=(x, 20)))
        self.screen.blit(tours_2, tours_2.get_rect(topright=(x, 50)))
        self.screen.blit(vitesse_2, vitesse_2.get_rect(topright=(x, 80)))

        # Chronomètre en bas au milieu
        chrono = self.font_course.render(temps, True, COLOR_TEXT)

        self.screen.blit(
            chrono,
            chrono.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 35))
        )
    
    # Afficher le menu pause
    def _draw_pause(self) -> None:
        """Affiche le menu de pause au centre de la fenêtre."""

        # Centre de la fenêtre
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
        options = ["REPRENDRE", "QUITTER"]

        for i, label in enumerate(options):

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

            # Le bouton sélectionné devient jaune
            if i == self.selection_pause:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            # Afficher le texte du bouton
            text_surf = self.font.render(label, True, couleur)
            self.screen.blit(
                text_surf, text_surf.get_rect(center=rect.center)
            )
    
    # Dessiner un aperçu du circuit
    def _draw_circuit_preview(self, image_rect: pygame.Rect) -> None:
        """Dessine et affiche un aperçu du circuit sélectionné."""

        # Si le circuit n'a pas changé, afficher l'ancien aperçu
        if self.apercu_circuit is not None and self.ancien_circuit == self.selection_circuit:
            rect = self.apercu_circuit.get_rect(center=image_rect.center)
            self.screen.blit(self.apercu_circuit, rect)
            return

        # On crée une grille vide
        grid = [
            [RoadTile(col, row) for col in range(GRID_COLS)]
            for row in range(GRID_ROWS)
        ]

        # Charger le circuit sélectionné
        modele = GameModel()

        if self.selection_circuit == 0:
            modele.build_track(grid)
            modele.place_blocks(grid)

        elif self.selection_circuit == 1:
            modele.build_track_volcano(grid)
            modele.place_blocks_volcano(grid)

        # Créer une surface pour dessiner le circuit
        apercu = pygame.Surface(
            (GRID_COLS * TILE_SIZE, GRID_ROWS * TILE_SIZE)
        )

        # Sauvegarder la surface principale
        ecran = self.screen

        # Dessiner sur la surface de l'aperçu
        self.screen = apercu

        # Afficher le circuit avec les virages arrondis
        self._draw_smooth_track(grid, self.selection_circuit)

        # Afficher les blocs par-dessus les terrains
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                tile = grid[row][col]

                x = col * TILE_SIZE
                y = row * TILE_SIZE

                self._draw_block(tile, x, y, grid, self.selection_circuit)

        # Récupérer la surface principale
        self.screen = ecran

        # Calculer le facteur de réduction
        facteur = min(
            image_rect.width / apercu.get_width(),
            image_rect.height / apercu.get_height()
        )

        # Réduire la taille du circuit
        largeur = int(apercu.get_width() * facteur)
        hauteur = int(apercu.get_height() * facteur)

        apercu = pygame.transform.smoothscale(
            apercu, (largeur, hauteur)
        )

        # Sauvegarder l'aperçu et le numéro du circuit
        self.apercu_circuit = apercu
        self.ancien_circuit = self.selection_circuit

        # Centrer et afficher l'aperçu
        rect = apercu.get_rect(center=image_rect.center)
        self.screen.blit(apercu, rect)

    # Afficher le menu de choix du circuit
    def _draw_circuit_selection(self) -> None:
        """Affiche le menu de sélection des circuits et leur aperçu."""

        # Centre de la fenêtre
        cx = WINDOW_WIDTH // 2

        # Titre du menu
        titre = self.font_titre.render(
            "CHOIX DU CIRCUIT", True, COLOR_ACCENT
        )
        self.screen.blit(
            titre, titre.get_rect(center=(cx, 100))
        )

        # Liste des circuits
        options = self.circuits

        # Position de la colonne à gauche
        x = 70
        largeur = 180

        for i, nom in enumerate(options):

            # Position et taille des boutons
            y = 230 + i * 65
            rect = pygame.Rect(x, y, largeur, 45)

            pygame.draw.rect(
                self.screen, COLOR_PANEL, rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER,
                rect, 2, border_radius=8
            )

            # Le bouton sélectionné devient jaune
            selectionne = (
                i == self.selection_circuit
                and not self.selection_retour
            )

            if selectionne:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            texte = self.font.render(nom, True, couleur)
            self.screen.blit(
                texte, texte.get_rect(center=rect.center)
            )

        # Emplacement de l'image du circuit à droite
        image_rect = pygame.Rect(330, 210, 600, 400)

        pygame.draw.rect(
            self.screen, COLOR_PANEL, image_rect, border_radius=8
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER,
            image_rect, 2, border_radius=8
        )

        # Afficher l'aperçu du circuit
        if len(self.circuits) > 0:
            self._draw_circuit_preview(image_rect)

        # Bouton RETOUR en bas au milieu
        bouton = pygame.Rect(
            cx - 75, WINDOW_HEIGHT - 100, 150, 40
        )

        pygame.draw.rect(
            self.screen, COLOR_PANEL, bouton, border_radius=8
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER,
            bouton, 2, border_radius=8
        )

        # Le bouton sélectionné devient jaune
        if self.selection_retour:
            couleur = COLOR_ACCENT
        else:
            couleur = COLOR_TEXT

        texte = self.font.render("RETOUR", True, couleur)
        self.screen.blit(
            texte, texte.get_rect(center=bouton.center)
        )

    # Afficher la fenêtre de fin de course
    def _draw_finish(self, gagnant, temps_course) -> None:
        """Affiche le gagnant, le temps de course et le menu de fin."""

        # Centre de la fenêtre
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2

        # Petite fenêtre au centre
        panneau = pygame.Rect(cx - 170, cy - 115, 340, 230)

        pygame.draw.rect(
            self.screen, COLOR_PANEL, panneau, border_radius=12
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER,
            panneau, 2, border_radius=12
        )

        # Message de félicitations
        titre = self.font.render(
            "FÉLICITATIONS !", True, COLOR_ACCENT
        )
        self.screen.blit(
            titre, titre.get_rect(center=(cx, cy - 85))
        )

        # Afficher le gagnant
        texte_gagnant = self.font.render(
            f"Le joueur {gagnant} a gagné !", True, COLOR_TEXT
        )
        self.screen.blit(
            texte_gagnant, texte_gagnant.get_rect(center=(cx, cy - 45))
        )

        # Convertir le temps en minutes et secondes
        secondes = temps_course // 1000
        minutes = secondes // 60
        secondes = secondes % 60
        temps = f"{minutes:02}:{secondes:02}"

        # Afficher le temps de course
        texte_temps = self.font.render(
            f"Temps de course : {temps}", True, COLOR_TEXT
        )
        self.screen.blit(
            texte_temps, texte_temps.get_rect(center=(cx, cy - 10))
        )

        # Les deux boutons du menu de fin
        options = ["RETOUR AU MENU PRINCIPAL", "QUITTER"]

        for i, label in enumerate(options):

            # Position et taille des boutons
            y = cy + 35 + i * 50
            rect = pygame.Rect(cx - 125, y - 17, 250, 34)

            pygame.draw.rect(
                self.screen, COLOR_BG, rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER,
                rect, 2, border_radius=8
            )

            # Le bouton sélectionné devient jaune
            if i == self.selection_fin:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            # Afficher le texte du bouton
            texte = self.font_bouton_fin.render(label, True, couleur)
            self.screen.blit(
                texte, texte.get_rect(center=rect.center)
            )

    # Afficher le compte à rebours avant la course
    def _draw_countdown(self, temps_decompte) -> None:
        """Affiche le compte à rebours avant le départ de la course."""

        # Choisir le texte selon le temps écoulé
        if temps_decompte < 1000:
            texte = "3"
        elif temps_decompte < 2000:
            texte = "2"
        elif temps_decompte < 3000:
            texte = "1"
        else:
            texte = "GO !"

        # Afficher le texte en jaune
        chiffre = self.font_decompte.render(
            texte, True, COLOR_ACCENT
        )

        # Placer le texte au centre du circuit
        rect = chiffre.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        )

        self.screen.blit(chiffre, rect)

    def _is_void_block(self, grid, row, col) -> bool:
        """Vérifie si une case contient un bloc de type void."""
        return (
            0 <= row < len(grid)
            and 0 <= col < len(grid[0])
            and grid[row][col].block is not None
            and grid[row][col].block.name == "void"
        )
   
    def _get_void_component(self, grid, start_row, start_col) -> set:
        """Regroupe les blocs de type void voisins."""

        component = {(start_row, start_col)}
        pending = [(start_row, start_col)]

        while pending:
            row, col = pending.pop()

            voisins = [
                (row - 2, col),
                (row + 2, col),
                (row, col - 2),
                (row, col + 2)
            ]

            for r, c in voisins:
                if self._is_void_block(grid, r, c):
                    if (r, c) not in component:
                        component.add((r, c))
                        pending.append((r, c))

        return component
    
    def _draw_irregular_lake(self, x, y, width, height, lave=False) -> None:
        """Dessine un lac d'eau ou de lave avec des contours irréguliers."""

        # Couleurs selon le type de lac
        if lave:
            couleur_lac = (255, 80, 0)
            couleur_vague = (255, 180, 50)
        else:
            couleur_lac = (20, 120, 210)
            couleur_vague = (130, 220, 255)

        centre_x = x + width / 2
        centre_y = y + height / 2

        points = []

        for i in range(64):
            angle = 2 * math.pi * i / 64

            deformation = (
                1
                + 0.11 * math.sin(3 * angle + 0.5)
                + 0.07 * math.sin(5 * angle - 0.8)
                + 0.04 * math.cos(7 * angle + 0.2)
            )

            px = centre_x + math.cos(angle) * width * 0.39 * deformation
            py = centre_y + math.sin(angle) * height * 0.39 * deformation

            points.append((int(px), int(py)))

        # Dessiner le lac avec des bords lisses
        pygame.gfxdraw.filled_polygon(
            self.screen, points, couleur_lac
        )
        pygame.gfxdraw.aapolygon(
            self.screen, points, couleur_lac
        )

        # Ajouter les vagues
        dimension = min(width, height)
        largeur_vague = int(dimension * 0.42)
        hauteur_vague = max(6, int(dimension * 0.12))
        espace = int(dimension * 0.14)

        for i in range(3):
            rect = pygame.Rect(
                int(centre_x - largeur_vague / 2),
                int(centre_y - hauteur_vague - espace + i * espace),
                largeur_vague,
                hauteur_vague
            )

            pygame.draw.arc(
                self.screen,
                couleur_vague,
                rect,
                0,
                math.pi,
                max(1, TILE_SIZE // 16)
            )

    def _get_contours(self, grid) -> dict:
        """Récupère les bordures des cases appartenant à la piste."""

        contours = {}

        # Vérifier si la case appartient à la zone
        def appartient(row, col) -> bool:
            """Vérifie si la case appartient à la zone."""
            tile = grid[row][col]
            return tile.terrain.name != "grass"

        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):

                if not appartient(row, col):
                    continue

                x = col * TILE_SIZE
                y = row * TILE_SIZE
                t = TILE_SIZE

                # Bordure du haut
                if row == 0 or not appartient(row - 1, col):
                    contours.setdefault((x, y), []).append((x + t, y))

                # Bordure de droite
                if col == GRID_COLS - 1 or not appartient(row, col + 1):
                    contours.setdefault((x + t, y), []).append((x + t, y + t))

                # Bordure du bas
                if row == GRID_ROWS - 1 or not appartient(row + 1, col):
                    contours.setdefault((x + t, y + t), []).append((x, y + t))

                # Bordure de gauche
                if col == 0 or not appartient(row, col - 1):
                    contours.setdefault((x, y + t), []).append((x, y))

        return contours   

    def _build_contours(self, grid) -> list:
        """Relie les segments pour former les contours fermés du circuit."""

        segments = self._get_contours(grid)
        contours = []

        # Relier les segments entre eux
        while segments:
            depart = next(iter(segments))
            point = depart
            contour = []

            while point in segments:
                contour.append(point)

                # Récupérer le point suivant
                suivant = segments[point].pop(0)

                # Supprimer le point si sa liste est vide
                if not segments[point]:
                    del segments[point]

                point = suivant

                if point == depart:
                    break

            # Garder uniquement les contours fermés
            if point == depart and len(contour) > 2:
                contours.append(contour)

        return contours       

    def _smooth_contour(self, contour, passages=5) -> list:
        """Lisse et arrondit les contours du circuit."""

        # Atténuer les escaliers du contour
        for _ in range(passages):
            nouveaux_points = []

            for i in range(len(contour)):
                precedent = contour[(i - 1) % len(contour)]
                actuel = contour[i]
                suivant = contour[(i + 1) % len(contour)]

                x = (precedent[0] + actuel[0] + suivant[0]) / 3
                y = (precedent[1] + actuel[1] + suivant[1]) / 3

                nouveaux_points.append((x, y))

            contour = nouveaux_points

        # Arrondir le contour
        for _ in range(3):
            nouveaux_points = []

            for i in range(len(contour)):
                p1 = contour[i]
                p2 = contour[(i + 1) % len(contour)]

                q = (
                    0.75 * p1[0] + 0.25 * p2[0],
                    0.75 * p1[1] + 0.25 * p2[1]
                )

                r = (
                    0.25 * p1[0] + 0.75 * p2[0],
                    0.25 * p1[1] + 0.75 * p2[1]
                )

                nouveaux_points.append(q)
                nouveaux_points.append(r)

            contour = nouveaux_points

        return contour

    def _draw_smooth_track(self, grid, numero_circuit=0) -> None:
        """Dessine la piste et les terrains spéciaux avec des contours arrondis."""

        # Récupérer les contours du circuit
        contours = self._build_contours(grid)

        # Classer les contours du plus grand au plus petit
        contours.sort(key=len, reverse=True)

        # Choisir la couleur du fond
        if numero_circuit == 1:
            couleur_fond = rock.color
        else:
            couleur_fond = grass.color

        self.screen.fill(couleur_fond)

        # Dessiner les contours arrondis de la route
        for i, contour in enumerate(contours):

            points = self._smooth_contour(contour)

            if i == 0:
                couleur = road.color
            else:
                couleur = couleur_fond

            pygame.draw.polygon(self.screen, couleur, points)

        # Afficher les terrains spéciaux avec coins arrondis
        for row, ligne in enumerate(grid):
            for col, tile in enumerate(ligne):

                nom = tile.terrain.name

                if nom in ("ice", "dirt"):

                    haut = self._same_terrain(grid, row - 1, col, nom)
                    bas = self._same_terrain(grid, row + 1, col, nom)
                    gauche = self._same_terrain(grid, row, col - 1, nom)
                    droite = self._same_terrain(grid, row, col + 1, nom)

                    rayon = TILE_SIZE // 3

                    pygame.draw.rect(
                        self.screen,
                        tile.terrain.color,
                        (
                            col * TILE_SIZE,
                            row * TILE_SIZE,
                            TILE_SIZE,
                            TILE_SIZE
                        ),
                        border_top_left_radius=rayon if not haut and not gauche else 0,
                        border_top_right_radius=rayon if not haut and not droite else 0,
                        border_bottom_left_radius=rayon if not bas and not gauche else 0,
                        border_bottom_right_radius=rayon if not bas and not droite else 0
                    )

    def _draw_block(self, tile, x, y, grid, numero_circuit=0) -> None:
        """Dessine les différents blocs du circuit."""

        if tile.block is None:
            return

        # Dessiner le bloc une seule fois
        if numero_circuit == 1 and tile.block.name == "checkpoint_1":
            if tile.row % 2 != 0 or tile.col % 2 != 1:
                return
        elif tile.row % 2 != 0 or tile.col % 2 != 0:
            return

        taille_bloc = TILE_SIZE * 2
        nom = tile.block.name

        # Ligne de départ et d'arrivée en damier
        if nom in ("start1", "start2", "finish"):
            taille = taille_bloc // 8

            for ligne in range(8):
                for colonne in range(2):
                    couleur = (255, 255, 255) if (ligne + colonne) % 2 == 0 else (0, 0, 0)

                    pygame.draw.rect(
                        self.screen,
                        couleur,
                        (
                            x + taille_bloc // 2 - taille + colonne * taille,
                            y + ligne * taille,
                            taille, taille
                        )
                    )

        # Checkpoints : bandes jaunes
        elif nom.startswith("checkpoint_"):
            for i in range(4):

                # Checkpoint du bas du circuit volcanique
                if numero_circuit == 1 and nom == "checkpoint_1":
                    rect = (
                        x + taille_bloc // 4,
                        y + taille_bloc // 16 + i * (taille_bloc // 4),
                        taille_bloc // 2,
                        taille_bloc // 8
                    )

                # Autres checkpoints
                else:
                    rect = (
                        x + taille_bloc // 16 + i * (taille_bloc // 4),
                        y + taille_bloc // 4,
                        taille_bloc // 8,
                        taille_bloc // 2
                    )

                # Éviter les bandes qui dépassent de la route
                if numero_circuit == 1:

                    if nom == "checkpoint_2" and tile.col == 4 and i >= 3:
                        continue
                    if nom == "checkpoint_1" and tile.row == 22 and i >= 2:
                        continue

                pygame.draw.rect(self.screen, (255, 220, 0), rect)

                # Ajouter une bande à gauche des checkpoints latéraux
                if numero_circuit == 1 and i == 0:

                    if (nom == "checkpoint_0" and tile.col == 26
                        or nom == "checkpoint_2" and tile.col == 2):

                        rect_gauche = (
                            rect[0] - taille_bloc // 4,
                            rect[1],
                            rect[2],
                            rect[3]
                        )

                        pygame.draw.rect(
                            self.screen, (255, 220, 0), rect_gauche
                        )

        # Boost : flèche bleue
        elif nom == "boost":
            points = [
                (x + taille_bloc // 6, y + taille_bloc * 3 // 8),
                (x + taille_bloc // 2, y + taille_bloc * 3 // 8),
                (x + taille_bloc // 2, y + taille_bloc // 4),
                (x + taille_bloc * 7 // 8, y + taille_bloc // 2),
                (x + taille_bloc // 2, y + taille_bloc * 3 // 4),
                (x + taille_bloc // 2, y + taille_bloc * 5 // 8),
                (x + taille_bloc // 6, y + taille_bloc * 5 // 8)
            ]

            # Orienter les boosts du circuit volcanique
            if numero_circuit == 1:

                # Boost à droite : vers le bas
                if tile.col == 22:
                    points = [
                        (x + taille_bloc - (py - y), y + (px - x))
                        for px, py in points
                    ]

                # Boost à gauche : vers le haut
                elif tile.col == 2:
                    points = [
                        (x + (py - y), y + taille_bloc - (px - x))
                        for px, py in points
                    ]
            # Orienter le boost du circuit 1 vers le bas
            if numero_circuit == 0:
                points = [
                    (x + taille_bloc - (py - y), y + (px - x))
                    for px, py in points
                ]
            pygame.draw.polygon(self.screen, (0, 180, 255), points)

        # Lac avec forme irrégulière
        elif nom == "void":

            row = tile.row
            col = tile.col

            component = self._get_void_component(
                grid, row, col
            )

            # Dessiner chaque lac une seule fois
            if (row, col) != min(component):
                return

            min_row = min(r for r, c in component)
            max_row = max(r for r, c in component)

            min_col = min(c for r, c in component)
            max_col = max(c for r, c in component)

            x_lac = min_col * TILE_SIZE
            y_lac = min_row * TILE_SIZE

            largeur = (max_col - min_col + 2) * TILE_SIZE
            hauteur = (max_row - min_row + 2) * TILE_SIZE

            self._draw_irregular_lake(
                x_lac, y_lac, largeur, hauteur,
                lave=(numero_circuit == 1)
            )
    
    def _same_terrain(self, grid, row, col, terrain_name) -> bool:
        """Vérifie si une case possède le même type de terrain."""

        if row < 0 or row >= len(grid):
            return False

        if col < 0 or col >= len(grid[0]):
            return False

        return grid[row][col].terrain.name == terrain_name