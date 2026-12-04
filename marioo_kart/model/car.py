import pygame
import math
from constants import (
    CAR_ACCELERATION,
    CAR_WIDTH,
    CAR_HEIGHT,
    TILE_SIZE,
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
    """Représente une voiture, sa dynamique et son apparence."""

    def __init__(self, start_col: int, start_row: int, couleur=(220, 50, 50)) -> None:
        """Initialise la position, la physique et l'apparence de la voiture."""
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0

        # Couleur de la voiture
        self.couleur = couleur
        self.sprite = self.build_sprite()

        # Vecteur vitesse pour distinguer l'avance et la glisse latérale
        self.vx: float = 0.0
        self.vy: float = 0.0

        # Angle de braquage des roues (en degrés) et état de dérapage automatique (drift)
        self.steer_angle: float = 0.0
        self.is_drifting: bool = False

    # Vecteurs d'orientation et angle entre deux vecteurs :
    def _forward_and_lateral_vectors(
        self,
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        """Calcule les vecteurs unitaires avant et latéral à partir de self.angle."""
        angle_rad = math.radians(self.angle)

        # Vecteur direction vers l'avant de la voiture
        forward_x = math.cos(angle_rad)
        forward_y = math.sin(angle_rad)

        # Vecteur perpendiculaire à l'avant : sert à séparer ce qui pousse et ce qui glisse
        lateral_x = -forward_y
        lateral_y = forward_x

        return (forward_x, forward_y), (lateral_x, lateral_y)

    @staticmethod
    def _angle_between_vectors_deg(
        ax: float,
        ay: float,
        bx: float,
        by: float,
    ) -> float:
        """Retourne l'angle en degrés (entre 0 et 180) entre deux vecteurs 2D."""
        norm_a = math.hypot(ax, ay)
        norm_b = math.hypot(bx, by)

        # Si l'un des deux vecteurs est nul (voiture à l'arrêt), l'écart angulaire est nul
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0

        # Produit scalaire normalisé
        dot_product = ax * bx + ay * by  # cos(theta) = (u . v) / (||u|| * ||v||)
        cos_theta = max(-1.0, min(1.0, dot_product / (norm_a * norm_b)))
        return math.degrees(math.acos(cos_theta))

    # Ajout de l'accélération, du freinage, de la marche arrière et de la traction selon le terrain :
    def update_longitudinal_speed(
        self,
        throttle: float,
        longitudinal_speed: float,
        traction: float,
    ) -> float:
        """Calcule la vitesse le long de l'axe avant (avant, frein, marche arrière)."""
        # Aucune poussée tant qu'aucune touche d'accélération ou de frein/recul n'est pressée
        accel = 0.0

        if throttle > 0:
            accel = throttle * CAR_ACCELERATION * traction
        elif throttle < 0:
            # Si la voiture avance déjà nettement, on freine, sinon on enclenche la marche arrière
            if longitudinal_speed > 0.3:
                accel = throttle * CAR_BRAKE_FORCE * max(0.3, traction)
            else:
                accel = throttle * CAR_REVERSE_ACCELERATION * max(0.35, traction)

        new_speed = longitudinal_speed + accel

        # Bornage des vitesses avant et arrière pour garder une conduite jouable
        if new_speed > CAR_MAX_SPEED:
            new_speed = CAR_MAX_SPEED
        elif new_speed < -CAR_MAX_REVERSE_SPEED:
            new_speed = -CAR_MAX_REVERSE_SPEED

        return new_speed

    # Braquage et rotation de la voiture :
    def update_steering(self, steer_input: float) -> None:
        """Met à jour l'angle de braquage des roues (gauche > 0, droite < 0, sinon retour vers 0)."""
        # Convention trigonométrique : gauche augmente l'angle, droite le diminue
        if steer_input > 0:
            self.steer_angle = min(
                CAR_MAX_STEER_ANGLE,
                self.steer_angle + CAR_STEER_SPEED * steer_input
            )
        elif steer_input < 0:
            self.steer_angle = max(
                -CAR_MAX_STEER_ANGLE,
                self.steer_angle + CAR_STEER_SPEED * steer_input
            )
        else:
            # Ramener les roues au neutre lorsqu'aucune touche de direction n'est tenue :
            if abs(self.steer_angle) <= CAR_STEER_RETURN:
                self.steer_angle = 0.0
            elif self.steer_angle > 0:
                self.steer_angle -= CAR_STEER_RETURN
            else:
                self.steer_angle += CAR_STEER_RETURN

    def update_rotation(self, longitudinal_speed: float) -> None:
        """Fait pivoter l'orientation de la voiture selon le braquage et la vitesse."""
        current_speed = math.hypot(self.vx, self.vy)

        # Ne pas faire pivoter la voiture sur place lorsqu'elle est quasi immobile :
        if current_speed <= 0.15 or abs(self.steer_angle) < 0.01:
            return

        # Réduit la vitesse angulaire à faible vitesse
        speed_factor = min(1.0, current_speed / 3.0)

        # On inverse le sens de rotation en marche arrière
        reverse_sign = -1.0 if longitudinal_speed < -0.2 else 1.0

        # Ratio de braquage * vitesse angulaire max * facteur de vitesse * sens (marche avant/arrière)
        delta_angle = (
            (self.steer_angle / CAR_MAX_STEER_ANGLE)
            * CAR_TURN_SPEED
            * speed_factor
            * reverse_sign
        )
        self.angle = (self.angle + delta_angle) % 360.0

    # Dérapage automatique et frottements :
    def _apply_drift_and_drag(
        self,
        forward_x: float,
        forward_y: float,
        lateral_x: float,
        lateral_y: float,
        terrain_props: dict[str, float],
    ) -> tuple[float, float]:
        """Détermine l'état de drift et applique les frottements du terrain et de l'air."""
        longitudinal_speed = self.vx * forward_x + self.vy * forward_y
        lateral_speed = self.vx * lateral_x + self.vy * lateral_y
        current_speed = math.hypot(self.vx, self.vy)

        drift_angle = self._angle_between_vectors_deg(
            forward_x, forward_y, self.vx, self.vy
        )

        self.is_drifting = (
            current_speed > 0.6
            and drift_angle >= terrain_props["drift_threshold_deg"]
        )

        if self.is_drifting:
            effective_drift_grip = min(1.0, terrain_props["drift_grip"] * GRIP_SCALE)
            lateral_speed *= max(0.0, 1.0 - effective_drift_grip)
            longitudinal_speed *= max(0.0, 1.0 - terrain_props["drift_drag"])
        else:
            # Hors drift : traction faible (glace / terre) => glisse latérale plus marquée
            base_lateral_grip = 0.70 * terrain_props["traction"]
            normal_grip = min(1.0, base_lateral_grip * GRIP_SCALE)
            lateral_speed *= max(0.0, 1.0 - normal_grip)

        air_factor = max(0.0, 1.0 - AIR_DRAG)
        longitudinal_speed *= air_factor
        lateral_speed *= air_factor

        return longitudinal_speed, lateral_speed

    # Mise à jour globale d'une frame :
    def update_physics(
        self,
        throttle: float,
        steer_input: float,
        terrain_name: str = DEFAULT_TERRAIN,
    ) -> None:
        """Exécute une étape de physique : braquage, rotation, drift/frottements, poussée et déplacement."""
        if hasattr(terrain_name, "name"):
            terrain_key = terrain_name.name
        else:
            terrain_key = str(terrain_name)

        terrain_props = TERRAIN_PHYSICS.get(
            terrain_key, TERRAIN_PHYSICS[DEFAULT_TERRAIN]
        )

        # 1. Braquage des roues et rotation de la caisse
        self.update_steering(steer_input)
        current_longitudinal = (
            self.vx * math.cos(math.radians(self.angle))
            + self.vy * math.sin(math.radians(self.angle))
        )
        self.update_rotation(current_longitudinal)

        # 2. Vecteurs après rotation et calcul du drift + frottements du terrain et de l'air
        (forward_x, forward_y), (lateral_x, lateral_y) = (
            self._forward_and_lateral_vectors()
        )
        longitudinal_speed, lateral_speed = self._apply_drift_and_drag(
            forward_x, forward_y, lateral_x, lateral_y, terrain_props
        )

        # 3. Accélération / freinage / marche arrière selon la traction du terrain
        effective_traction = terrain_props["traction"] * GRIP_SCALE
        longitudinal_speed = self.update_longitudinal_speed(
            throttle, longitudinal_speed, effective_traction
        )

        # 4. Recomposition du vecteur vitesse global et déplacement
        self.vx = forward_x * longitudinal_speed + lateral_x * lateral_speed
        self.vy = forward_y * longitudinal_speed + lateral_y * lateral_speed

        if abs(self.vx) < 1e-4 and abs(self.vy) < 1e-4 and throttle == 0:
            self.vx = 0.0
            self.vy = 0.0

        self.speed = math.hypot(self.vx, self.vy)
        self.x += self.vx
        self.y += self.vy

    # Initialiser l'apparence de la voiture
    def build_sprite(self) -> pygame.Surface:
        """Crée l'image rectangulaire de la voiture selon CAR_WIDTH et CAR_HEIGHT."""
        length = max(CAR_WIDTH, CAR_HEIGHT)
        width = min(CAR_WIDTH, CAR_HEIGHT)
        sprite = pygame.Surface((length, width), pygame.SRCALPHA)

        pygame.draw.rect(
            sprite,
            self.couleur,
            (0, 0, length, width),
            border_radius=5,
        )

        # Repère visuel à l'avant (côté droit à angle = 0)
        pygame.draw.rect(
            sprite,
            (255, 220, 120),
            (length - 10, 4, 8, max(4, width - 8)),
            border_radius=2,
        )

        return sprite

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne l'image pivotée de la voiture et son rectangle centré sur (self.x, self.y)."""
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))

        return rotated, rect