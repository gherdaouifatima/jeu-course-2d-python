import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    GRID_ROWS, GRID_COLS,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        #police d'ecriture
        self.font = pygame.font.SysFont("Arial", 24)
        # on ajoute une police plus grande pour le titre du jeu on est passe de 24 a 50
        self.font_titre = pygame.font.SysFont("Arial", 50, bold=True)
        # Police pour les informations de course
        self.font_course = pygame.font.SysFont("Arial", 22, bold=True)

        # Le bouton JOUER est selectionne au debut(menu principale)
        self.selection = 0
        # le bouton REPRENDRE est selectionne au debut(menu pause)
        self.selection_pause = 0

        # Liste provisoire des circuits
        self.circuits = [ "Circuit 1", "Circuit 2", "Circuit 3", "Circuit 4"]
        #self.circuits = [ "Circuit 1"]
        # Circuit selectionne par defaut
        self.selection_circuit = 0
        # False = circuit selectionne, True = bouton RETOUR
        self.selection_retour = False  

        # Le bouton RETOUR est selectionne au debut dans le menu de la fin
        self.selection_fin = 0 

        # Petite police pour les boutons du menu de fin
        self.font_bouton_fin = pygame.font.SysFont("Arial", 17)

        # Grande police pour le compte a rebours
        self.font_decompte = pygame.font.SysFont("Arial", 100, bold=True)

        # Sauvegarde de l'apercu du circuit
        self.apercu_circuit = None
        self.ancien_circuit = None

    #Affichage selon l'etat du jeu
    def draw(self, model: GameModel, temps_course=0, temps_decompte=0) -> None:

        # On efface l'ecran
        self.screen.fill(COLOR_BG)

        # Si  menu principal
        if model.state == GameState.MENU:
            self._draw_menu(model)

        # Si course en cours
        elif model.state == GameState.RACING:
            self._draw_racing(model, temps_course)

        # Si jeu en pause
        elif model.state == GameState.PAUSE:

            # On affiche le circuit et les voitures
            self._draw_racing(model, temps_course)

            # On superpose le menu pause par-dessus
            self._draw_pause()
        #chois du circuit
        elif model.state == GameState.CIRCUIT_SELECTION:
            self._draw_circuit_selection()

        
        # Si la course est terminee
        elif model.state == GameState.FINISHED:

            # Afficher le circuit derriere la fenetre
            self._draw_racing(model, temps_course)

            # Afficher la fenetre de fin
            self._draw_finish(model.gagnant, temps_course)

        # Si le compte a rebours est en cours
        elif model.state == GameState.COUNTDOWN:

            # Afficher le circuit et les voitures
            self._draw_racing(model, temps_course)

            # Afficher le chiffre au centre
            self._draw_countdown(temps_decompte)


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


    def _draw_racing(self, model: GameModel, temps_course=0) -> None:

        if model.circuit is None:
            return

        
        #commente pour donut
        # Dessiner le circuit avec les virages arrondis
        self._draw_smooth_track(model.circuit.grid, model.numero_circuit)

        #decomente  pour donut 
        #self._draw_circuit(model.circuit.grid)
        # Dessiner les blocs
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                tile = model.circuit.grid[row][col]
                x = col * TILE_SIZE
                y = row * TILE_SIZE

                self._draw_block(tile, x, y, model.numero_circuit)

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

        # Recuperer les informations du joueur 1
        tours_j1 = model.lap_count

        if model.car is not None:
            vitesse_j1 = model.car.speed
        else:
            vitesse_j1 = 0

        # Valeurs provisoires du joueur 2
        tours_j2 = 1
        vitesse_j2 = 72


        # Recuperer les informations du joueur 2
        tours_j2 = model.lap_count2

        if model.car2 is not None:
            vitesse_j2 = model.car2.speed


        # Convertir les millisecondes en minutes et secondes
        secondes = temps_course // 1000
        minutes = secondes // 60
        secondes = secondes % 60

        temps = f"{minutes:02}:{secondes:02}"

        # Joueur 1 en haut a gauche
        nom_j1 = self.font_course.render("JOUEUR 1", True, COLOR_ACCENT)
        tours_1 = self.font.render(f"Tours : {tours_j1}/3", True, COLOR_TEXT)
        vitesse_1 = self.font.render(f"{vitesse_j1:.1f} px/image", True, COLOR_TEXT)

        self.screen.blit(nom_j1, (20, 20))
        self.screen.blit(tours_1, (20, 50))
        self.screen.blit(vitesse_1, (20, 80))

        # Joueur 2 en haut a droite
        nom_j2 = self.font_course.render("JOUEUR 2", True, COLOR_ACCENT)
        tours_2 = self.font.render(f"Tours : {tours_j2}/3", True, COLOR_TEXT)
        #vitesse_2 = self.font.render(f"{vitesse_j2} km/h", True, COLOR_TEXT)
        vitesse_2 = self.font.render(f"{vitesse_j2:.1f} px/image", True, COLOR_TEXT)

        x = WINDOW_WIDTH - 20

        self.screen.blit(nom_j2, nom_j2.get_rect(topright=(x, 20)))
        self.screen.blit(tours_2, tours_2.get_rect(topright=(x, 50)))
        self.screen.blit(vitesse_2, vitesse_2.get_rect(topright=(x, 80)))

        # Chronometre en bas au milieu
        chrono = self.font_course.render(temps, True, COLOR_TEXT)

        self.screen.blit(
            chrono,
            chrono.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 35))
        )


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


    # Dessiner un aperçu du circuit
    def _draw_circuit_preview(self, image_rect):

        from model.road_tile import RoadTile
        from model.game_model import GameModel
        from constants import GRID_ROWS, GRID_COLS

        # Si le circuit n'a pas change, afficher l'ancien apercu
        if self.apercu_circuit is not None and self.ancien_circuit == self.selection_circuit:
            rect = self.apercu_circuit.get_rect(center=image_rect.center)
            self.screen.blit(self.apercu_circuit, rect)
            return
        
        # On cree une grille vide
        grid = [
            [RoadTile(col, row) for col in range(GRID_COLS)]
            for row in range(GRID_ROWS)
        ]

        # Recuperer le circuit selectionne
        modele = GameModel()

        if self.selection_circuit == 1:
            modele.build_track_volcano(grid)
            modele.place_blocks_volcano(grid)
        else:
            modele.build_track(grid)
            modele.place_blocks(grid)

        # Creer une surface pour dessiner le circuit
        apercu = pygame.Surface(
            (GRID_COLS * TILE_SIZE, GRID_ROWS * TILE_SIZE)
        )

        # Sauvegarder la surface principale
        ecran = self.screen

        # Dessiner sur la surface de l'apercu
        self.screen = apercu

        # Afficher le circuit avec les virages arrondis
        self._draw_smooth_track(grid, self.selection_circuit)

        # Afficher les blocs
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                tile = grid[row][col]
                x = col * TILE_SIZE
                y = row * TILE_SIZE

                self._draw_block(tile, x, y, self.selection_circuit)

        # Recuperer la surface principale
        self.screen = ecran

        # Calculer la taille des cases dans l'apercu
        taille = min(
            image_rect.width // GRID_COLS,
            image_rect.height // GRID_ROWS
        )

        # Reduire la taille du circuit
        apercu = pygame.transform.scale(
            apercu, (GRID_COLS * taille, GRID_ROWS * taille)
        )

        # Sauvegarder l'apercu et le numero du circuit
        self.apercu_circuit = apercu
        self.ancien_circuit = self.selection_circuit

        # Centrer et afficher l'apercu
        rect = apercu.get_rect(center=image_rect.center)
        self.screen.blit(apercu, rect)


    # Afficher le menu de choix du circuit
    def _draw_circuit_selection(self) -> None:

        # Centre de la fenetre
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

        # Position de la colonne a gauche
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

            # Le bouton selectionne devient jaune
            if nom == "RETOUR":
                selectionne = self.selection_retour
            else:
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

        # Emplacement de l'image du circuit a droite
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
        cx = WINDOW_WIDTH // 2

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

        # Le bouton selectionne devient jaune
        if self.selection_retour:
            couleur = COLOR_ACCENT
        else:
            couleur = COLOR_TEXT

        texte = self.font.render("RETOUR", True, couleur)
        self.screen.blit(
            texte, texte.get_rect(center=bouton.center)
        )




    # Afficher la fenetre de fin de course
    def _draw_finish(self, gagnant, temps_course) -> None:

        # Centre de la fenetre
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2

        # Petite fenetre au centre
        panneau = pygame.Rect(cx - 170, cy - 115, 340, 230)

        pygame.draw.rect(
            self.screen, COLOR_PANEL, panneau, border_radius=12
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER,
            panneau, 2, border_radius=12
        )

        # Message de felicitations
        titre = self.font.render(
            "FELICITATIONS !", True, COLOR_ACCENT
        )
        self.screen.blit(
            titre, titre.get_rect(center=(cx, cy - 85))
        )

        # Afficher le gagnant
        texte_gagnant = self.font.render(
            f"Le joueur {gagnant} a gagne !", True, COLOR_TEXT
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
        options = [
            ("RETOUR AU MENU PRINCIPAL", GameState.MENU),
            ("QUITTER", None)
        ]

        for i, (label, _) in enumerate(options):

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

            # Le bouton selectionne devient jaune
            if i == self.selection_fin:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT

            # Afficher le texte du bouton
            texte = self.font_bouton_fin.render(label, True, couleur)
            self.screen.blit(
                texte, texte.get_rect(center=rect.center)
            )



    # Afficher le compte a rebours avant la course
    def _draw_countdown(self, temps_decompte) -> None:

        # Choisir le texte selon le temps ecoule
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


#si donut comente a partir d ici jusqu'a prochain commentaire 

    def _get_contours(self, grid, zone="route"):

        contours = {}

        # Verifier si la case appartient a la zone
        def appartient(row, col):

            tile = grid[row][col]

            if zone == "lave":
                return tile.block is not None and tile.block.name == "void"

            if zone == "terre":
                return tile.terrain.name == "dirt"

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
    def _build_contours(self, grid, zone="route"):

        segments = self._get_contours(grid, zone)
        contours = []

        # Relier les segments entre eux
        while segments:
            depart = next(iter(segments))
            point = depart
            contour = []

            while point in segments:
                contour.append(point)

                # Recuperer le point suivant
                suivant = segments[point].pop(0)

                # Supprimer le point si sa liste est vide
                if not segments[point]:
                    del segments[point]

                point = suivant

                if point == depart:
                    break

            # Garder uniquement les contours fermes
            if point == depart and len(contour) > 2:
                contours.append(contour)

        return contours
        
    def _smooth_contour(self, contour, passages=5):

        # Attenuer les escaliers du contour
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

    def _draw_smooth_track(self, grid, numero_circuit=0):

        # Recuperer les contours du circuit
        contours = self._build_contours(grid, "route")

        # Classer les contours du plus grand au plus petit
        contours.sort(key=len, reverse=True)

        # Recuperer les couleurs des terrains
        from model.road_tile import grass, road, rock, dirt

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

        # Afficher les terrains speciaux
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):

                tile = grid[row][col]

                if tile.terrain.name == "ice" or (
                    tile.terrain.name == "dirt" and numero_circuit != 1
                ):
                    x = col * TILE_SIZE
                    y = row * TILE_SIZE

                    self.screen.blit(tile.get_sprite(), (x, y))

        # Affichage du circuit volcanique
        if numero_circuit == 1:

            # Arrondir les zones de terre
            contours_terre = self._build_contours(grid, "terre")

            for contour in contours_terre:
                points = self._smooth_contour(contour, passages=0)
                pygame.draw.polygon(self.screen, dirt.color, points)

            # Arrondir les zones de lave
            contours_lave = self._build_contours(grid, "lave")

            for contour in contours_lave:
                points = self._smooth_contour(contour, passages=0)
                pygame.draw.polygon(self.screen, (255, 80, 0), points)

    def _draw_block(self, tile, x, y, numero_circuit=0):

        if tile.block is None:
            return

        nom = tile.block.name

        # La lave est deja dessinee dans _draw_smooth_track
        if nom == "void" and numero_circuit == 1:
            return

                # Checkpoints du circuit volcanique
        if numero_circuit == 1 and nom.startswith("checkpoint_"):

            t = TILE_SIZE

            # Checkpoints horizontaux a droite et a gauche
            if nom in ("checkpoint_0", "checkpoint_2"):
                pygame.draw.rect(
                    self.screen, (255, 220, 0),
                    (x + t // 4, y,
                     t // 4, t)
                )

            # Checkpoint vertical en bas
            elif nom == "checkpoint_1":
                pygame.draw.rect(
                    self.screen, (255, 220, 0),
                    (x, y + t // 4,
                     t, t // 4)
                )

            return

        # Dessiner le bloc uniquement sur la premiere case
        if numero_circuit == 1 and nom == "boost":

            if (tile.row, tile.col) not in [(15, 23), (10, 3)]:
                return

        elif tile.row % 2 != 0 or tile.col % 2 != 0:
            return

        taille_bloc = TILE_SIZE * 2

        # Ligne de depart et d'arrivee
        if nom in ("start1", "start2", "finish"):
            taille = taille_bloc // 8

            for ligne in range(8):
                for colonne in range(2):

                    couleur = (255, 255, 255) if (
                        ligne + colonne
                    ) % 2 == 0 else (0, 0, 0)

                    pygame.draw.rect(
                        self.screen, couleur,
                        (x + taille_bloc // 2 - taille + colonne * taille,
                         y + ligne * taille, taille, taille)
                    )

        # Checkpoints du premier circuit
        elif nom.startswith("checkpoint_"):
            for i in range(4):
                pygame.draw.rect(
                    self.screen, (255, 220, 0),
                    (x + taille_bloc // 16 + i * (taille_bloc // 4),
                     y + taille_bloc // 4,
                     taille_bloc // 8,
                     taille_bloc // 2)
                )

        # Boost : fleche bleue
        elif nom == "boost":

            points = [
                (taille_bloc // 6, taille_bloc * 3 // 8),
                (taille_bloc // 2, taille_bloc * 3 // 8),
                (taille_bloc // 2, taille_bloc // 4),
                (taille_bloc * 7 // 8, taille_bloc // 2),
                (taille_bloc // 2, taille_bloc * 3 // 4),
                (taille_bloc // 2, taille_bloc * 5 // 8),
                (taille_bloc // 6, taille_bloc * 5 // 8)
            ]

            if numero_circuit == 1:

                # Boost gauche vers le haut
                if tile.col == 3:
                    points = [
                        (py, taille_bloc - px)
                        for px, py in points
                    ]

                # Boost droit vers le bas
                else:
                    points = [
                        (taille_bloc - py, px)
                        for px, py in points
                    ]

            # Placer la fleche sur le circuit
            points = [(x + px, y + py) for px, py in points]

            pygame.draw.polygon(
                self.screen, (0, 180, 255), points
            )

        # Vide : eau bleue avec des vagues
        elif nom == "void":

            pygame.draw.rect(
                self.screen, (20, 120, 210),
                (x, y, taille_bloc, taille_bloc)
            )

            for i in range(3):
                pygame.draw.arc(
                    self.screen, (130, 220, 255),
                    (x + taille_bloc // 8,
                     y + taille_bloc // 8 + i * (taille_bloc // 4),
                     taille_bloc * 3 // 4,
                     taille_bloc // 4),
                    0, 3.14, max(1, taille_bloc // 20)
                )

        if tile.block is None:
            return

        nom = tile.block.name

        # Afficher la lave du circuit volcanique
        if nom == "void" and numero_circuit == 1:
            pygame.draw.rect(
                self.screen, (255, 80, 0),
                (x, y, TILE_SIZE, TILE_SIZE)
            )
            return

        # Dessiner le bloc uniquement sur la premiere case
        if tile.row % 2 != 0 or tile.col % 2 != 0:
            return

        taille_bloc = TILE_SIZE * 2

        # Ligne de départ et d'arrivée
        if nom in ("start1", "start2", "finish"):
            taille = taille_bloc // 8

            for ligne in range(8):
                for colonne in range(2):
                    couleur = (255, 255, 255) if (ligne + colonne) % 2 == 0 else (0, 0, 0)

                    pygame.draw.rect(self.screen, couleur,
                        (x + taille_bloc // 2 - taille + colonne * taille,
                         y + ligne * taille, taille, taille))

        # Checkpoints : bandes jaunes
        elif nom.startswith("checkpoint_"):
            for i in range(4):
                pygame.draw.rect(self.screen, (255, 220, 0),
                    (x + taille_bloc // 16 + i * (taille_bloc // 4),
                     y + taille_bloc // 4,
                     taille_bloc // 8,
                     taille_bloc // 2))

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

            pygame.draw.polygon(self.screen, (0, 180, 255), points)

        # Vide : eau bleue avec des vagues
        elif nom == "void":
            pygame.draw.rect(self.screen, (20, 120, 210),
                (x, y, taille_bloc, taille_bloc))

            for i in range(3):
                pygame.draw.arc(self.screen, (130, 220, 255),
                    (x + taille_bloc // 8,
                     y + taille_bloc // 8 + i * (taille_bloc // 4),
                     taille_bloc * 3 // 4,
                     taille_bloc // 4),
                    0, 3.14, max(1, taille_bloc // 20))