import pygame

from characters.Enemy import Enemy
from constants.paths import ASSETS
from core.Animation import AnimationConfig


class Bat(Enemy):
    FRAME_WIDTH = 46
    FRAME_HEIGHT = 30
    SPRITE_SCALE = 2

    ANIMATIONS = {
        "idle": AnimationConfig(ASSETS / "Enemies/Bat/Idle (46x30).png", 46, 30, 12, 0.1, True),
        "flying": AnimationConfig(ASSETS / "Enemies/Bat/Flying (46x30).png", 46, 30, 7, 0.075, True),
    }

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, pygame.Vector2(58, 42), floor_y, gravity=0, move_speed=245,
                         left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager,
                         animations=self.ANIMATIONS, platforms=platforms)
        self.sprite_scale = self.SPRITE_SCALE
        self.facing_multiplier = -1
        self.home = pygame.Vector2(position)
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.8

    def update_ai(self, player, dt):
        offset = player.position - self.position
        player_in_swoop_zone = abs(offset.x) <= 410 and -40 <= offset.y <= 330
        target = player.position if player_in_swoop_zone else self.home
        direction = target - self.position
        if direction.length_squared() > 16:
            self.velocity = direction.normalize() * (self.move_speed if player_in_swoop_zone else 150)
            self.animation.set_state("flying")
        else:
            self.velocity.update(0, 0)
            self.animation.set_state("idle")

    def physics(self, dt):
        self.position += self.velocity * dt
