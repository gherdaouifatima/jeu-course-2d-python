import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE , 
        CAR_MAX_SPEED,
        CAR_BRAKE_FORCE,
        CAR_REVERSE_ACCELERATION,
        CAR_MAX_REVERSE_SPEED,
        CAR_MAX_STEER_ANGLE,
        CAR_STEER_SPEED,
        CAR_STEER_RETURN,
        CAR_TURN_SPEED,
        AIR_DRAG,
        TERRAIN_PHYSICS,
        DEFAULT_TERRAIN,
)
GRIP_SCALE = 0.87
class Car:

    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.sprite = self.build_sprite()
        
        # Vecteur vitesse pour distinguer l'avance et la glisse laterale
        self.vx: float = 0.0
        self.vy: float = 0.0
        
        # Angle de braquage des roues (en degres) et etat de derapage automatique ( drift )
        self.steer_angle: float = 0.0
        self.is_drifting: bool = False

# vecteurs d'orientation et angle entre deux vecteurs : 
    def _forward_and_lateral_vectors( self,) -> tuple[tuple[float, float], tuple[float, float]]:
        """Calcule les vecteurs unitaires avant et lateral a partir de self.angle."""
        angle_rad = math.radians(self.angle)

        # Vecteur direction vers l'avant de la voiture
        forward_x = math.cos(angle_rad)
        forward_y = math.sin(angle_rad)

        # Vecteur perpendiculaire a l'avant : sert a separer ce qui pousse et ce qui glisse
        lateral_x = -forward_y
        lateral_y = forward_x

        return (forward_x, forward_y), (lateral_x, lateral_y)

    @staticmethod
    def _angle_between_vectors_deg( ax: float, 
                                    ay: float, 
                                    bx: float, 
                                    by: float) -> float:
        
        
        """Retourne l'angle en degres (entre 0 et 180) entre deux vecteurs 2D."""
        norm_a = math.hypot(ax, ay)
        norm_b = math.hypot(bx, by)

        # Si l'un des deux vecteurs est nul (voiture a l'arret), l'ecart angulaire est nul
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0

        # Produit scalaire normalise 
        dot_product = ax * bx + ay * by  # cos(theta) = (u . v) / (||u|| * ||v||)
        cos_theta = max(-1.0, min(1.0, dot_product / (norm_a * norm_b)))
        return math.degrees(math.acos(cos_theta))
    
    # Ajout de l'acceleration, du freinage, de la marche arriere et de la traction selon le terrain :
    def update_longitudinal_speed( self, 
                                  throttle: float, 
                                  longitudinal_speed: float, 
                                  traction: float) -> float:
        
        """Calcule la vitesse le long de l'axe avant (avant, frein, marche arriere)."""
        # Aucune poussee tant qu'aucune touche d'acceleration ou de frein/recul n'est pressee
        accel = 0.0

        if throttle > 0:
            accel = throttle * CAR_ACCELERATION * traction
        elif throttle < 0:
            # Si la voiture avance deja nettement, on freine, sinon on enclenche la marche arriere
            if longitudinal_speed > 0.3:
                accel = throttle * CAR_BRAKE_FORCE * max(0.3, traction)
            else:
                accel = throttle * CAR_REVERSE_ACCELERATION * max(0.35, traction)

        new_speed = longitudinal_speed + accel

        # Bornage des vitesses avant et arriere pour garder une conduite jouable
        if new_speed > CAR_MAX_SPEED:
            new_speed = CAR_MAX_SPEED
        elif new_speed < -CAR_MAX_REVERSE_SPEED:
            new_speed = -CAR_MAX_REVERSE_SPEED

        return new_speed
    
    # Braquage et rotation de la voiture : 
    def update_steering(self, steer_input: float) -> None:
        """ Mettre a jour l'angle de braquage des roues (gauche > 0, droite < 0, sinon retour vers 0)."""
        # Convention trigonometrique : gauche augmente l'angle, droite le diminue
        if steer_input > 0:
            self.steer_angle = min( CAR_MAX_STEER_ANGLE, self.steer_angle + CAR_STEER_SPEED * steer_input)
        elif steer_input < 0:
            self.steer_angle = max(-CAR_MAX_STEER_ANGLE, self.steer_angle + CAR_STEER_SPEED * steer_input)
        else:
            # Ramenee les roues au neutre lorqsu'aucune touche de direction n'est tenue: 
            if abs(self.steer_angle) <= CAR_STEER_RETURN:
                self.steer_angle = 0.0
            elif self.steer_angle > 0:
                self.steer_angle -= CAR_STEER_RETURN
            else:
                self.steer_angle += CAR_STEER_RETURN

    def update_rotation(self, longitudinal_speed: float) -> None:
        """Fait pivoter l'orientation de la voiture selon le braquage et la vitesse."""
        current_speed = math.hypot(self.vx, self.vy)

        # ne pas faire pivoter la voiture sur place lorsqu'elle est quasi immobile :
        if current_speed <= 0.15 or abs(self.steer_angle) < 0.01:
            return

        # Reduit la vitesse angulaire a faible vitesse 
        speed_factor = max(0.35, min(1.0, current_speed / 2.5))

        # on inverse le sens de rotation en marche arriere
        reverse_sign = -1.0 if longitudinal_speed < -0.1 else 1.0

      
        # Ratio de braquage * vitesse angulaire max * facteur de vitesse * sens (marche avant/arriere)
        delta_angle = ((self.steer_angle / CAR_MAX_STEER_ANGLE) * CAR_TURN_SPEED * speed_factor * reverse_sign )
        self.angle = (self.angle + delta_angle) % 360.0
    
    
    # Derapage automatique et frottements :
    def _apply_drift_and_drag(
        self,
        forward_x: float,
        forward_y: float,
        lateral_x: float,
        lateral_y: float,
        terrain_props: dict[str, float], ) -> tuple[float, float]:
        
        """Determine l'etat de drift et applique les frottements du terrain et de l'air."""
        # Projection du vecteur vitesse (vx, vy) sur l'axe avant et l'axe lateral
        longitudinal_speed = self.vx * forward_x + self.vy * forward_y
        lateral_speed = self.vx * lateral_x + self.vy * lateral_y
        current_speed = math.hypot(self.vx, self.vy)

        # Ecart angulaire entre l'orientation de la voiture et sa trajectoire reelle
        drift_angle = self._angle_between_vectors_deg( forward_x, forward_y, self.vx, self.vy )

        # Le drift se declenche automatiquement au-dela du seuil du terrain si la voiture roule assez vite
        self.is_drifting = ( current_speed > 1.2 and drift_angle >= terrain_props["drift_threshold_deg"])

        if self.is_drifting:
            effective_grip = min(1.0, terrain_props["drift_grip"] * GRIP_SCALE)
            lateral_speed *= max(0.0, 1.0 - effective_grip)
            longitudinal_speed *= max(0.0, 1.0 - terrain_props["drift_drag"])
        else:
            normal_grip = min(1.0, 0.75 * GRIP_SCALE)
            lateral_speed *= max(0.0, 1.0 - normal_grip)

        # Frottements de l'air appliques aux deux composantes de vitesse
        air_factor = max(0.0, 1.0 - AIR_DRAG)
        longitudinal_speed *= air_factor
        lateral_speed *= air_factor

        return longitudinal_speed, lateral_speed

# Mise a jour globale d'une frame :
    def update_physics(
        self,
        throttle: float,
        steer_input: float,
        terrain_name: str = DEFAULT_TERRAIN,
    ) -> None:
        """Execute une etape de physique : braquage, drift/frottements, rotation, poussee et deplacement."""
        if hasattr(terrain_name, "name"):
            terrain_key = terrain_name.name
        else:
            terrain_key = str(terrain_name)

        terrain_props = TERRAIN_PHYSICS.get(
            terrain_key, TERRAIN_PHYSICS[DEFAULT_TERRAIN]
        )

        # Braquage des roues selon la commande
        self.update_steering(steer_input)

        # Vecteurs courants et application du drift automatique + frottements (terrain et air)
        (forward_x, forward_y), (lateral_x, lateral_y) = (
            self._forward_and_lateral_vectors()
        )
        longitudinal_speed, lateral_speed = self._apply_drift_and_drag(
            forward_x, forward_y, lateral_x, lateral_y, terrain_props
        )

        # Rotation de la caisse selon le braquage et la vitesse longitudinale
        self.update_rotation(longitudinal_speed)

        # Nouveaux axes apres rotation et mise a jour de la vitesse avant/arriere/frein
        (forward_x, forward_y), (lateral_x, lateral_y) = (
            self._forward_and_lateral_vectors()
        )
        effective_traction = terrain_props["traction"] * GRIP_SCALE
        longitudinal_speed = self.update_longitudinal_speed( throttle, longitudinal_speed, effective_traction)

        # Recomposition du vecteur vitesse global dans le repere du jeu
        self.vx = forward_x * longitudinal_speed + lateral_x * lateral_speed
        self.vy = forward_y * longitudinal_speed + lateral_y * lateral_speed

        # on evite les micro-glissements residuels quand la voiture est quasi a l'arret
        if abs(self.vx) < 1e-4 and abs(self.vy) < 1e-4 and throttle == 0:
            self.vx = 0.0
            self.vy = 0.0

        # Mise a jour de la vitesse scalaire et de la position (x, y)
        self.speed = math.hypot(self.vx, self.vy)
        self.x += self.vx
        self.y += self.vy
        
        
    # initialiser l'apparence de la voiture   
    def build_sprite(self) -> pygame.Surface:
        """Cree l'image rectangulaire de la voiture selon CAR_WIDTH et CAR_HEIGHT."""
        # Surface transparente pour garder une rotation propre sans fond noir
        length = max(CAR_WIDTH, CAR_HEIGHT)
        width = min(CAR_WIDTH, CAR_HEIGHT)
        sprite = pygame.Surface((length, width), pygame.SRCALPHA)

        # Corps principal de la voiture
        pygame.draw.rect(
            sprite,
            (220, 50, 50),
            (0, 0, length, width),
            border_radius=5,
        )

        # Repere visuel a l'avant de la voiture pour distinguer le sens de marche
        pygame.draw.rect(
            sprite,
            (255, 220, 120),
            (length - 10, 4, 8, max(4, width - 8)),
            border_radius=2,
        )

        return sprite
# 
    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne l'image pivotee de la voiture et son rectangle centre sur (self.x, self.y)"""

        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        
        return rotated, rect