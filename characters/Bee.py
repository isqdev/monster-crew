import math

import pygame

from characters.Enemy import Enemy
from constants.paths import ASSETS
from core.Animation import AnimationConfig
from objects.EnemyProjectile import EnemyProjectile


class Bee(Enemy):
    FRAME_WIDTH = 36
    FRAME_HEIGHT = 34
    SPRITE_SCALE = 2
    ATTACK_RANGE = 480

    ANIMATIONS = {
        "idle": AnimationConfig(ASSETS / "Enemies/Bee/Idle (36x34).png", 36, 34, 6, 0.1, True),
        "attack": AnimationConfig(ASSETS / "Enemies/Bee/Attack (36x34).png", 36, 34, 8, 0.07, False),
    }

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, pygame.Vector2(52, 46), floor_y, gravity=0, move_speed=0,
                         left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager,
                         animations=self.ANIMATIONS, platforms=platforms)
        self.sprite_scale = self.SPRITE_SCALE
        self.facing_multiplier = -1
        self.home_y = position.y
        self.shoot_cooldown = 0.0
        self.spawned_projectiles = []
        self.contact_damage = 1

    def update_ai(self, player, dt):
        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        self.velocity.y = (self.home_y + math.sin(pygame.time.get_ticks() / 450) * 16 - self.position.y) * 3
        offset = player.position - self.position
        in_range = abs(offset.x) <= self.ATTACK_RANGE and abs(offset.y) <= 180
        if not in_range:
            self.animation.set_state("idle")
            return
        direction = 1 if offset.x >= 0 else -1
        self.facing = direction
        if self.shoot_cooldown == 0:
            origin = pygame.Vector2(self.position.x + direction * 28 - 16, self.position.y - 16)
            aim = offset.normalize() if offset.length_squared() else pygame.Vector2(direction, 0)
            self.spawned_projectiles.append(
                EnemyProjectile(origin, aim * 390, ASSETS / "Enemies/Bee/Bullet.png", 520)
            )
            self.shoot_cooldown = 1.45
            self.animation.set_state("attack", force=True)
        else:
            self.animation.set_state("idle")

    def physics(self, dt):
        self.position += self.velocity * dt

    def drain_projectiles(self):
        projectiles, self.spawned_projectiles = self.spawned_projectiles, []
        return projectiles
