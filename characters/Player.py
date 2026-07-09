import pygame

from characters.Character import Character
from characters.PlayerAnimation import PLAYER_ANIMATIONS
from constants.paths import Audio
from constants.paths import Tiles


def _load_sound(path, volume):
    try:
        sound = pygame.mixer.Sound(str(path))
    except (pygame.error, FileNotFoundError):
        return None
    sound.set_volume(volume)
    return sound


class Player(Character):
    ANIMATIONS = PLAYER_ANIMATIONS

    FRAME_SIZE = 32
    SPRITE_SCALE = 2
    SOLID_COLLIDER_SIZE = pygame.Vector2(34, 52)

    def __init__(self, position, collider_size, floor_y, gravity=1400, jump_speed=600, move_speed=320, color=(220, 40, 40), left_wall=0, right_wall=None, sprite_manager=None, platforms=None):
        super().__init__(position, collider_size, floor_y, gravity=gravity, jump_speed=jump_speed, move_speed=move_speed, color=color, left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager, animations=Player.ANIMATIONS, platforms=platforms)
        self.floor_y = floor_y
        self.gravity = gravity
        self.jump_speed = jump_speed
        self.move_speed = move_speed
        self.color = color
        self.on_ground = False
        self.sprite_scale = Player.SPRITE_SCALE
        self.max_health = 5
        self.health = self.max_health
        self.damage_cooldown = 0.5
        self.damage_timer = 0.0
        self.health_display_timer = 0.0
        self.jump_count = 0
        self.used_double_jump = False
        self.was_on_ground = False
        self.jump_was_pressed = False
        self.knockback_strength = 800
        self.knockback_up = 420
        self.footstep_sound = _load_sound(Audio.FOOTSTEP, 0.3)
        self.jump_sound = _load_sound(Audio.JUMP_2, 0.35)
        self.damage_sound = _load_sound(Audio.DAMAGE, 0.45)
        self.footstep_interval = 0.28
        self.footstep_timer = 0.0
        self.was_walking_on_ground = False

    def update(self, dt):
        if self.on_ground and not self.was_on_ground:
            self.jump_count = 0
            self.used_double_jump = False
        if self.damage_timer > 0:
            self.damage_timer = max(0.0, self.damage_timer - dt)
        if self.health_display_timer > 0:
            self.health_display_timer = max(0.0, self.health_display_timer - dt)
        self.update_animation_state()
        super().update(dt)
        self.update_footstep_audio(dt)
        self.was_on_ground = self.on_ground

    def update_animation_state(self):
        if self.damage_timer > 0:
            self.animation.set_state("hit")
        elif not self.on_ground:
            if self.used_double_jump:
                self.animation.set_state("double_jump")
            else:
                self.animation.set_state("jump")
        elif abs(self.velocity.x) > 0:
            self.animation.set_state("run")
        else:
            self.animation.set_state("idle")

    def update_footstep_audio(self, dt):
        is_walking_on_ground = self.on_ground and abs(self.velocity.x) > 0.1
        if not is_walking_on_ground:
            self.footstep_timer = 0.0
            self.was_walking_on_ground = False
            return

        if not self.was_walking_on_ground:
            if self.footstep_sound is not None:
                self.footstep_sound.play()
            self.footstep_timer = self.footstep_interval
            self.was_walking_on_ground = True
            return

        self.footstep_timer -= dt
        if self.footstep_timer <= 0:
            if self.footstep_sound is not None:
                self.footstep_sound.play()
            self.footstep_timer = self.footstep_interval

    def handle_input(self, keys):
        self.velocity.x = 0
        if keys[pygame.K_a]:
            self.velocity.x -= self.move_speed
        if keys[pygame.K_d]:
            self.velocity.x += self.move_speed

        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_w]
        jump_just_pressed = jump_pressed and not self.jump_was_pressed
        if jump_just_pressed and self.jump_count in (0, 1):
            was_grounded = self.on_ground
            self.velocity.y = -self.jump_speed
            self.on_ground = False
            self.jump_count += 1
            if self.jump_sound is not None:
                self.jump_sound.play()
            if self.jump_count == 2 and not was_grounded:
                self.used_double_jump = True
        self.jump_was_pressed = jump_pressed

        if keys[pygame.K_s] and not self.on_ground:
            self.velocity.y += self.gravity * 0.5

    def take_damage(self, amount=1, knockback=None, knockback_distance=None, knockback_duration=0.25, knockback_up_distance=None):
        if self.damage_timer > 0:
            return
        self.health = max(0, self.health - amount)
        self.damage_timer = self.damage_cooldown
        self.health_display_timer = 1.0
        if self.damage_sound is not None:
            self.damage_sound.play()
        if knockback is not None:
            direction = pygame.Vector2(knockback)
            if abs(direction.x) < 0.01:
                direction.x = 1.0
            if direction.length_squared() != 0:
                direction = direction.normalize()
            if knockback_distance is not None:
                speed = knockback_distance / max(0.01, knockback_duration)
                self.velocity.x = direction.x * speed
            else:
                self.velocity.x = direction.x * self.knockback_strength
            if knockback_up_distance is not None:
                self.velocity.y = -knockback_up_distance / max(0.01, knockback_duration)
            else:
                self.velocity.y = min(direction.y * self.knockback_up, -self.knockback_up)
            self.on_ground = False
            self.jump_count = 1
