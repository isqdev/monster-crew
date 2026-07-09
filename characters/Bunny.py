import pygame

from characters.BunnyAnimation import BUNNY_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class Bunny(Enemy):
    FRAME_WIDTH = 34
    FRAME_HEIGHT = 44
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 5

    ANIMATIONS = BUNNY_ANIMATIONS

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(Bunny.FRAME_WIDTH - 8, Bunny.FRAME_HEIGHT - 4) * Bunny.SPRITE_SCALE
        super().__init__(
            position,
            collider_size,
            floor_y,
            move_speed=180,
            color=(230, 210, 220),
            left_wall=left_wall,
            right_wall=right_wall,
            sprite_manager=sprite_manager,
            animations=Bunny.ANIMATIONS,
            platforms=platforms,
        )
        self.sprite_scale = Bunny.SPRITE_SCALE
        self.facing_multiplier = -1
        self.jump_speed = 780
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.8
        self.contact_knockback_up_blocks = 1.1
        self.contact_knockback_duration = 0.24
        self.jump_cooldown = 0.9
        self.jump_timer = 0.0
        self.hit_timer = 0.0
        self.hit_duration = 0.45

    def update_ai(self, player, dt):
        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("hit")
            return

        if self.jump_timer > 0:
            self.jump_timer = max(0.0, self.jump_timer - dt)

        block_size = Tiles.GRASS.height * 2
        offset = player.position - self.position
        if abs(offset.y) > block_size * 2.5:
            self.velocity.x = 0
            self.animation.set_state("idle")
            return

        if abs(offset.x) <= block_size * Bunny.DETECT_BLOCKS and self.on_ground and self.jump_timer == 0:
            direction = 1 if offset.x > 0 else -1
            self.velocity.x = direction * self.move_speed
            self.velocity.y = -self.jump_speed
            self.on_ground = False
            self.jump_timer = self.jump_cooldown

        if not self.on_ground:
            if self.velocity.y < 0:
                self.animation.set_state("jump")
            else:
                self.animation.set_state("fall")
        elif abs(self.velocity.x) > 0:
            self.animation.set_state("run")
        else:
            self.animation.set_state("idle")

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit")
