import math
import pygame

from characters.GhostAnimation import GHOST_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class Ghost(Enemy):
    FRAME_WIDTH = 44
    FRAME_HEIGHT = 30
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 4

    ANIMATIONS = GHOST_ANIMATIONS

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(Ghost.FRAME_WIDTH - 10, Ghost.FRAME_HEIGHT - 2) * Ghost.SPRITE_SCALE
        super().__init__(
            position,
            collider_size,
            floor_y,
            gravity=0,
            move_speed=170,
            color=(180, 220, 255),
            left_wall=left_wall,
            right_wall=right_wall,
            sprite_manager=sprite_manager,
            animations=Ghost.ANIMATIONS,
            platforms=platforms,
        )
        self.sprite_scale = Ghost.SPRITE_SCALE
        self.facing_multiplier = -1
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.8
        self.contact_knockback_up_blocks = 1.0
        self.contact_knockback_duration = 0.24
        self.home_y = position.y
        self.float_range = 18
        self.float_speed = 2.4
        self.visibility_timer = 0.0
        self.visibility_duration = 0.22
        self.visible = False
        self.hit_timer = 0.0
        self.hit_duration = 0.45
        self.on_ground = False

    def update_ai(self, player, dt):
        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.update(0, 0)
            self.animation.set_state("hit")
            return

        if self.visibility_timer > 0:
            self.visibility_timer = max(0.0, self.visibility_timer - dt)

        block_size = Tiles.GRASS.height * 2
        offset = player.position - self.position
        detect_player = abs(offset.x) <= block_size * Ghost.DETECT_BLOCKS and abs(offset.y) <= block_size * 2.2

        if detect_player and not self.visible and self.visibility_timer == 0:
            self.visible = True
            self.visibility_timer = self.visibility_duration
            self.animation.set_state("appear", force=True)
        elif not detect_player and self.visible and self.visibility_timer == 0:
            self.visible = False
            self.visibility_timer = self.visibility_duration
            self.animation.set_state("disappear", force=True)

        if self.visibility_timer > 0:
            self.velocity.update(0, 0)
            return

        if self.visible:
            direction = offset.normalize() if offset.length_squared() != 0 else pygame.Vector2(0, 0)
            self.velocity.x = direction.x * self.move_speed
            float_target = self.home_y + math.sin(pygame.time.get_ticks() / 1000 * self.float_speed) * self.float_range
            self.velocity.y = (float_target - self.position.y) * 4
            self.animation.set_state("idle")
        else:
            self.velocity.update(0, 0)
            self.animation.set_state("idle")

    def physics(self, dt):
        self.position += self.velocity * dt

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit")
