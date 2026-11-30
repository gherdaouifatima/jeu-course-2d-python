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