import pygame

from characters.DuckAnimation import DUCK_ANIMATIONS
from characters.Enemy import Enemy
from constants.paths import Tiles


class Duck(Enemy):
    FRAME_WIDTH = 36
    FRAME_HEIGHT = 36
    SPRITE_SCALE = 2
    DETECT_BLOCKS = 4

    ANIMATIONS = DUCK_ANIMATIONS

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        collider_size = pygame.Vector2(Duck.FRAME_WIDTH - 8, Duck.FRAME_HEIGHT - 4) * Duck.SPRITE_SCALE
        super().__init__(
            position,
            collider_size,
            floor_y,
            move_speed=220,
            color=(220, 180, 80),
            left_wall=left_wall,
            right_wall=right_wall,
            sprite_manager=sprite_manager,
            animations=Duck.ANIMATIONS,
            platforms=platforms,
        )
        self.sprite_scale = Duck.SPRITE_SCALE
        self.facing_multiplier = -1
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.9
        self.contact_knockback_up_blocks = 1.1
        self.contact_knockback_duration = 0.24
        self.jump_speed = 760
        self.attack_timer = 0.0
        self.attack_duration = 0.16
        self.jump_cooldown = 0.0
        self.jump_cooldown_duration = 0.75
        self.hit_timer = 0.0
        self.hit_duration = 0.45

    def update_ai(self, player, dt):
        if self.hit_timer > 0:
            self.hit_timer = max(0.0, self.hit_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("hit")
            return

        if self.jump_cooldown > 0:
            self.jump_cooldown = max(0.0, self.jump_cooldown - dt)

        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("anticipation")
            if self.attack_timer == 0:
                direction = 1 if player.position.x > self.position.x else -1
                self.velocity.x = direction * self.move_speed
                self.velocity.y = -self.jump_speed
                self.on_ground = False
            return

        block_size = Tiles.GRASS.height * 2
        offset = player.position - self.position
        if self.on_ground and self.jump_cooldown == 0 and abs(offset.x) <= block_size * Duck.DETECT_BLOCKS and abs(offset.y) <= block_size * 1.5:
            self.attack_timer = self.attack_duration
            self.jump_cooldown = self.jump_cooldown_duration
            self.animation.set_state("anticipation", force=True)
            return

        if not self.on_ground:
            if self.velocity.y < 0:
                self.animation.set_state("jump")
            else:
                self.animation.set_state("fall")
        else:
            self.velocity.x = 0
            self.animation.set_state("idle")

    def on_hit_player(self):
        self.hit_timer = self.hit_duration
        self.animation.set_state("hit")
