import pygame

from characters.Enemy import Enemy
from constants.paths import ASSETS
from core.Animation import AnimationConfig


class Rino(Enemy):
    FRAME_WIDTH = 52
    FRAME_HEIGHT = 34
    SPRITE_SCALE = 2
    DETECT_RANGE = 620

    ANIMATIONS = {
        "idle": AnimationConfig(ASSETS / "Enemies/Rino/Idle (52x34).png", 52, 34, 11, 0.09, True),
        "run": AnimationConfig(ASSETS / "Enemies/Rino/Run (52x34).png", 52, 34, 6, 0.055, True),
    }

    def __init__(self, position, floor_y, patrol_left=None, patrol_right=None, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, pygame.Vector2(86, 56), floor_y, move_speed=135,
                         left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager,
                         animations=self.ANIMATIONS, platforms=platforms)
        self.sprite_scale = self.SPRITE_SCALE
        self.facing_multiplier = -1
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.direction = -1
        self.charge_speed = 390
        self.contact_damage = 1
        self.contact_knockback_blocks = 7.5
        self.contact_knockback_up_blocks = 2.2
        self.contact_knockback_duration = 0.34

    def update_ai(self, player, dt):
        offset = player.position - self.position
        if abs(offset.x) <= self.DETECT_RANGE and abs(offset.y) <= 105:
            self.direction = 1 if offset.x >= 0 else -1
            self.velocity.x = self.direction * self.charge_speed
            self.animation.set_state("run")
            return
        if self.patrol_left is not None and self.position.x <= self.patrol_left:
            self.direction = 1
        elif self.patrol_right is not None and self.position.x >= self.patrol_right:
            self.direction = -1
        self.velocity.x = self.direction * self.move_speed
        self.animation.set_state("run")
