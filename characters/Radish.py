import pygame

from characters.RadishAnimation import RADISH_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class Radish(Enemy):
    FRAME_WIDTH = 30
    FRAME_HEIGHT = 38
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 5

    ANIMATIONS = RADISH_ANIMATIONS

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(Radish.FRAME_WIDTH - 6, Radish.FRAME_HEIGHT - 4) * Radish.SPRITE_SCALE
        super().__init__(
            position,
            collider_size,
            floor_y,
            move_speed=190,
            color=(200, 80, 90),
            left_wall=left_wall,
            right_wall=right_wall,
            sprite_manager=sprite_manager,
            animations=Radish.ANIMATIONS,
            platforms=platforms,
        )
        self.sprite_scale = Radish.SPRITE_SCALE
        self.facing_multiplier = -1
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.7
        self.contact_knockback_up_blocks = 1.0
        self.contact_knockback_duration = 0.24
        self.hit_timer = 0.0
        self.hit_duration = 0.45
        self.idle_swap_timer = 0.0
        self.idle_swap_duration = 0.6
        self.use_second_idle = False

    def update_ai(self, player, dt):
        self.idle_swap_timer += dt
        if self.idle_swap_timer >= self.idle_swap_duration:
            self.idle_swap_timer = 0.0
            self.use_second_idle = not self.use_second_idle

        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("hit")
            return

        block_size = Tiles.GRASS.height * 2
        offset = player.position - self.position
        if abs(offset.y) <= block_size * 1.5 and abs(offset.x) <= block_size * Radish.DETECT_BLOCKS:
            direction = 1 if offset.x > 0 else -1
            self.velocity.x = direction * self.move_speed
            self.animation.set_state("run")
            return

        self.velocity.x = 0
        self.animation.set_state("idle_2" if self.use_second_idle else "idle_1")

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit")
