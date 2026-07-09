import pygame

from characters.ChickenAnimation import CHICKEN_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class Chicken(Enemy):
    FRAME_WIDTH = 32
    FRAME_HEIGHT = 34
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 5

    ANIMATIONS = CHICKEN_ANIMATIONS

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(Chicken.FRAME_WIDTH, Chicken.FRAME_HEIGHT) * Chicken.SPRITE_SCALE
        super().__init__(
            position, collider_size, floor_y, move_speed=220, color=(180, 170, 90), left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager, animations=Chicken.ANIMATIONS, platforms=platforms
        )
        self.sprite_scale = Chicken.SPRITE_SCALE
        self.facing_multiplier = -1
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.4
        self.contact_knockback_up_blocks = 0.9
        self.contact_knockback_duration = 0.25
        self.hit_timer = 0.0
        self.hit_duration = 0.5

    def update_ai(self, player, dt):
        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("hit")
            return

        block_size = Tiles.GRASS.height * 2
        range_x = block_size * Chicken.DETECT_BLOCKS
        offset = player.position - self.position
        if abs(offset.y) > block_size * 2:
            self.velocity.x = 0
            self.animation.set_state("idle")
            return

        if abs(offset.x) <= range_x:
            direction = 1 if offset.x > 0 else -1
            self.velocity.x = direction * self.move_speed
            self.animation.set_state("run")
        else:
            self.velocity.x = 0
            self.animation.set_state("idle")

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit")
