import pygame

from constants.paths import Sprites
from core.Animation import AnimationConfig
from core.GameObject import DynamicObject


class Trampoline(DynamicObject):
    FRAME_SIZE = 28
    SCALE = 2
    WIDTH = FRAME_SIZE * SCALE
    HEIGHT = FRAME_SIZE * SCALE
    JUMP_FRAMES = 8

    ANIMATIONS: dict[str, AnimationConfig] = {
        "jump": AnimationConfig(
            path=Sprites.TRAMPOLINE_JUMP,
            frame_width=FRAME_SIZE,
            frame_height=FRAME_SIZE,
            frame_count=JUMP_FRAMES,
            speed=0.06,
            loop=False,
        )
    }

    def __init__(self, position, sprite_manager=None, bounce_speed=1000):
        super().__init__("trampoline", position, sprite_manager=sprite_manager, animations=None)
        self.width = Trampoline.WIDTH
        self.height = Trampoline.HEIGHT
        self.bounce_speed = bounce_speed
        self.jump_until = 0

        if self.sprite_manager is None:
            raise ValueError("sprite_manager is required for Trampoline")

        idle_frame = pygame.image.load(Sprites.TRAMPOLINE_IDLE).convert_alpha()
        idle_frame = pygame.transform.scale2x(idle_frame)

        config = Trampoline.ANIMATIONS["jump"]
        frames = self.sprite_manager.get_sheet(
            config.path,
            config.frame_width,
            config.frame_height,
            config.frame_count,
        )
        frames = [pygame.transform.scale2x(frame) for frame in frames]
        if not frames:
            frames = [idle_frame]

        self.animation.add_state("idle", [idle_frame], speed=1.0, loop=True)
        self.animation.add_state("jump", frames, speed=config.speed, loop=config.loop)
        self.animation.set_state("idle")
        self.jump_duration_ms = int(len(frames) * config.speed * 1000)

    def get_collision_rect(self):
        return (self.position.x, self.position.y, self.width, self.height)

    def is_player_on_top(self, player, tolerance=2):
        player_left, player_top, player_width, player_height = player.get_collision_rect()
        player_right = player_left + player_width
        player_bottom = player_top + player_height
        within_x = player_right >= self.position.x and player_left <= self.position.x + self.width
        touching_top = abs(player_bottom - self.position.y) <= tolerance
        return within_x and touching_top

    def apply_effect(self, player):
        if player.velocity.y < 0:
            return
        if self.is_player_on_top(player):
            player.position.y = self.position.y - player.height / 2
            player.velocity.y = -self.bounce_speed
            player.on_ground = False
            now = pygame.time.get_ticks()
            self.animation.set_state("jump")
            self.jump_until = now + self.jump_duration_ms

    def update(self, dt):
        super().update(dt)
        if self.jump_until and pygame.time.get_ticks() >= self.jump_until:
            self.jump_until = 0
            self.animation.set_state("idle")

    def render(self, screen):
        if self.image is None:
            return
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))

