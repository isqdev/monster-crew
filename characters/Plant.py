import pygame

from characters.Enemy import Enemy
from constants.paths import ASSETS
from core.Animation import AnimationConfig
from objects.EnemyProjectile import EnemyProjectile


class Plant(Enemy):
    FRAME_WIDTH = 44
    FRAME_HEIGHT = 42
    SPRITE_SCALE = 2
    ATTACK_RANGE = 576

    ANIMATIONS = {
        "idle": AnimationConfig(ASSETS / "Enemies/Plant/Idle (44x42).png", 44, 42, 11, 0.1, True),
        "attack": AnimationConfig(ASSETS / "Enemies/Plant/Attack (44x42).png", 44, 42, 8, 0.07, False),
    }

    def __init__(self, position, floor_y, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, pygame.Vector2(58, 68), floor_y, move_speed=0,
                         left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager,
                         animations=self.ANIMATIONS, platforms=platforms)
        self.sprite_scale = self.SPRITE_SCALE
        self.facing_multiplier = -1
        self.shoot_cooldown = 0.0
        self.spawned_projectiles = []
        self.contact_damage = 1

    def update_ai(self, player, dt):
        self.velocity.x = 0
        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        offset = player.position - self.position
        in_range = 110 <= abs(offset.x) <= self.ATTACK_RANGE and abs(offset.y) <= 150
        if not in_range:
            self.animation.set_state("idle")
            return
        direction = 1 if offset.x >= 0 else -1
        self.facing = direction
        if self.shoot_cooldown == 0:
            origin = pygame.Vector2(self.position.x + direction * 34 - 16, self.position.y - 22)
            self.spawned_projectiles.append(
                EnemyProjectile(origin, (direction * 330, 0), ASSETS / "Enemies/Plant/Bullet.png", 620)
            )
            self.shoot_cooldown = 1.8
            self.animation.set_state("attack", force=True)
        else:
            self.animation.set_state("idle")

    def drain_projectiles(self):
        projectiles, self.spawned_projectiles = self.spawned_projectiles, []
        return projectiles
