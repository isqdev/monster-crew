import pygame

from characters.AngryPigAnimation import ANGRY_PIG_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class AngryPig(Enemy):
    FRAME_WIDTH = 36
    FRAME_HEIGHT = 30
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 7

    ANIMATIONS = ANGRY_PIG_ANIMATIONS

    def __init__(self, position, floor_y, patrol_left, patrol_right, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(AngryPig.FRAME_WIDTH - 8, AngryPig.FRAME_HEIGHT - 2) * AngryPig.SPRITE_SCALE
        super().__init__(
            position,
            collider_size,
            floor_y,
            move_speed=170,
            color=(180, 70, 80),
            left_wall=left_wall,
            right_wall=right_wall,
            sprite_manager=sprite_manager,
            animations=AngryPig.ANIMATIONS,
            platforms=platforms,
        )
        self.sprite_scale = AngryPig.SPRITE_SCALE
        self.facing_multiplier = -1
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.walk_speed = 120
        self.run_speed = 330
        self.direction = -1
        self.contact_damage = 1
        self.contact_knockback_blocks = 4
        self.contact_knockback_up_blocks = 1.4
        self.contact_knockback_duration = 0.28
        self.hit_timer = 0.0
        self.hit_duration = 0.45

    def update_ai(self, player, dt):
        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("hit_1")
            return

        block_size = Tiles.GRASS.height * 2
        offset = player.position - self.position
        can_detect_player = abs(offset.y) <= block_size * 1.5 and abs(offset.x) <= block_size * AngryPig.DETECT_BLOCKS

        if can_detect_player:
            self.direction = 1 if offset.x > 0 else -1
            self.velocity.x = self.direction * self.run_speed
            self.animation.set_state("run")
            return

        if self.position.x <= self.patrol_left:
            self.direction = 1
        elif self.position.x >= self.patrol_right:
            self.direction = -1

        self.velocity.x = self.direction * self.walk_speed
        self.animation.set_state("walk")

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit_1")
