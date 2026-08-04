import pygame

from characters.Enemy import Enemy
from constants.paths import ASSETS
from core.Animation import AnimationConfig


class Chameleon(Enemy):
    FRAME_WIDTH = 84
    FRAME_HEIGHT = 38
    SPRITE_SCALE = 2
    DETECT_RANGE = 600
    ATTACK_RANGE = 136

    ANIMATIONS = {
        "idle": AnimationConfig(ASSETS / "Enemies/Chameleon/Idle (84x38).png", 84, 38, 13, 0.09, True),
        "run": AnimationConfig(ASSETS / "Enemies/Chameleon/Run (84x38).png", 84, 38, 8, 0.08, True),
        "attack": AnimationConfig(ASSETS / "Enemies/Chameleon/Attack (84x38).png", 84, 38, 10, 0.065, False),
    }

    def __init__(self, position, floor_y, patrol_left=None, patrol_right=None, left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, pygame.Vector2(72, 58), floor_y, move_speed=230,
                         left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager,
                         animations=self.ANIMATIONS, platforms=platforms)
        self.sprite_scale = self.SPRITE_SCALE
        self.facing_multiplier = -1
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.direction = -1
        self.attack_cooldown = 0.0
        self.attack_timer = 0.0
        self.attack_windup = 0.38
        self.attack_landed = False
        self.contact_damage = 1

    def update_ai(self, player, dt):
        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        if self.attack_timer > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)
            self.velocity.x = 0
            self.animation.set_state("attack")
            if not self.attack_landed and self.attack_timer <= self.attack_windup * 0.35:
                direction = 1 if player.position.x >= self.position.x else -1
                if abs(player.position.x - self.position.x) <= self.ATTACK_RANGE and abs(player.position.y - self.position.y) <= 95:
                    player.take_damage(
                        1,
                        knockback=pygame.Vector2(direction, -0.5),
                        knockback_distance=260,
                        knockback_duration=0.24,
                        knockback_up_distance=105,
                    )
                self.attack_landed = True
            return

        offset = player.position - self.position
        if abs(offset.x) <= self.ATTACK_RANGE and abs(offset.y) <= 95 and self.attack_cooldown == 0:
            self.velocity.x = 0
            self.direction = 1 if offset.x >= 0 else -1
            self.facing = self.direction
            self.attack_timer = self.attack_windup
            self.attack_landed = False
            self.attack_cooldown = 1.35
            self.animation.set_state("attack", force=True)
            return

        if abs(offset.x) <= self.DETECT_RANGE and abs(offset.y) <= 150:
            self.direction = 1 if offset.x >= 0 else -1
            self.facing = self.direction
            self.velocity.x = self.direction * self.move_speed
            self.animation.set_state("run")
            return

        if self.patrol_left is not None and self.position.x <= self.patrol_left:
            self.direction = 1
        elif self.patrol_right is not None and self.position.x >= self.patrol_right:
            self.direction = -1
        self.velocity.x = self.direction * (self.move_speed * 0.55)
        self.animation.set_state("run")
