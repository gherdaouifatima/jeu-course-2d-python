import pygame

# Touches du joueur 1 (ZQSD)
touches_joueur1 = {
    pygame.K_z: "accelerate",
    pygame.K_s: "brake",
    pygame.K_q: "left",
    pygame.K_d: "right"
}

# Touches du joueur 2 (les flèches)
touches_joueur2 = {
    pygame.K_UP: "accelerate",
    pygame.K_DOWN: "brake",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right"
}


# Gestion des commandes des joueurs
class InputHandler:
    """Gère les commandes des deux joueurs."""
    # Initialisation des touches des joueurs
    def __init__(self):
        """Initialise les touches des deux joueurs."""
        self.joueur1 = touches_joueur1
        self.joueur2 = touches_joueur2

    # Vérification des touches appuyées
    def get_inputs(self, touches) -> dict:
        """Renvoie les actions correspondant aux touches appuyées."""
        clavier = pygame.key.get_pressed()

        actions = {
            "accelerate": False,
            "brake": False,
            "left": False,
            "right": False
        }

        for touche, action in touches.items():

            # Activation de la touche
            if clavier[touche]:
                actions[action] = True

        # On renvoie les actions du joueur
        return actions