import pygame

from characters.Enemy import Enemy
from constants.paths import ASSETS
from core.Animation import AnimationConfig
from objects.EnemyProjectile import EnemyProjectile


class Trunk(Enemy):
    FRAME_WIDTH = 64
    FRAME_HEIGHT = 32
    SPRITE_SCALE = 2
    ATTACK_RANGE = 520

    ANIMATIONS = {
        "idle": AnimationConfig(ASSETS / "Enemies/Trunk/Idle (64x32).png", 64, 32, 18, 0.08, True),
        "run": AnimationConfig(ASSETS / "Enemies/Trunk/Run (64x32).png", 64, 32, 14, 0.06, True),
        "attack": AnimationConfig(ASSETS / "Enemies/Trunk/Attack (64x32).png", 64, 32, 11, 0.065, False),
    }

    def __init__(self, position, floor_y, patrol_left=None, patrol_right=None, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, pygame.Vector2(76, 54), floor_y, move_speed=105,
                         left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager,
                         animations=self.ANIMATIONS, platforms=platforms)
        self.sprite_scale = self.SPRITE_SCALE
        self.facing_multiplier = -1
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.direction = -1
        self.shoot_cooldown = 0.0
        self.spawned_projectiles = []
        self.contact_damage = 1

    def update_ai(self, player, dt):
        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        offset = player.position - self.position
        can_shoot = 130 <= abs(offset.x) <= self.ATTACK_RANGE and abs(offset.y) <= 120
        if can_shoot:
            self.velocity.x = 0
            self.direction = 1 if offset.x >= 0 else -1
            self.facing = self.direction
            if self.shoot_cooldown == 0:
                origin = pygame.Vector2(self.position.x + self.direction * 42 - 16, self.position.y - 10)
                self.spawned_projectiles.append(
                    EnemyProjectile(origin, (self.direction * 350, 0), ASSETS / "Enemies/Trunk/Bullet.png", 580)
                )
                self.shoot_cooldown = 1.7
                self.animation.set_state("attack", force=True)
            else:
                self.animation.set_state("idle")
            return

        if self.patrol_left is not None and self.position.x <= self.patrol_left:
            self.direction = 1
        elif self.patrol_right is not None and self.position.x >= self.patrol_right:
            self.direction = -1
        self.velocity.x = self.direction * self.move_speed
        self.animation.set_state("run")

    def drain_projectiles(self):
        projectiles, self.spawned_projectiles = self.spawned_projectiles, []
        return projectiles
