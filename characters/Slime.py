import pygame

from characters.SlimeAnimation import SLIME_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class Slime(Enemy):
    FRAME_WIDTH = 44
    FRAME_HEIGHT = 30
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 4

    ANIMATIONS = SLIME_ANIMATIONS

    def __init__(self, position, floor_y, patrol_left=None, patrol_right=None, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(Slime.FRAME_WIDTH - 10, Slime.FRAME_HEIGHT - 4) * Slime.SPRITE_SCALE
        super().__init__(
            position,
            collider_size,
            floor_y,
            move_speed=120,
            color=(90, 180, 90),
            left_wall=left_wall,
            right_wall=right_wall,
            sprite_manager=sprite_manager,
            animations=Slime.ANIMATIONS,
            platforms=platforms,
        )
        self.sprite_scale = Slime.SPRITE_SCALE
        self.facing_multiplier = -1
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.direction = -1
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.1
        self.contact_knockback_up_blocks = 0.8
        self.contact_knockback_duration = 0.26
        self.hit_timer = 0.0
        self.hit_duration = 0.45

    def update_ai(self, player, dt):
        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("hit")
            return

        block_size = Tiles.GRASS.height * 2
        offset = player.position - self.position
        if abs(offset.y) <= block_size * 1.2 and abs(offset.x) <= block_size * Slime.DETECT_BLOCKS:
            self.direction = 1 if offset.x > 0 else -1
            self.velocity.x = self.direction * self.move_speed
            self.animation.set_state("run")
            return

        if self.patrol_left is not None and self.position.x <= self.patrol_left:
            self.direction = 1
        if self.patrol_right is not None and self.position.x >= self.patrol_right:
            self.direction = -1

        self.velocity.x = self.direction * (self.move_speed * 0.6)
        self.animation.set_state("idle")

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit")
