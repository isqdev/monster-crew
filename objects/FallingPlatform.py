import pygame

from constants.paths import Sprites
from core.GameObject import DynamicObject


class FallingPlatform(DynamicObject):
    FRAME_WIDTH = 32
    FRAME_HEIGHT = 10
    SCALE = 2
    WIDTH = FRAME_WIDTH * SCALE
    HEIGHT = FRAME_HEIGHT * SCALE
    FRAME_COUNT = 4

    def __init__(self, position, sprite_manager=None, fall_speed=450, respawn_delay=10.0):
        super().__init__("falling_platform", position, sprite_manager=sprite_manager, animations=None)
        self.width = FallingPlatform.WIDTH
        self.height = FallingPlatform.HEIGHT
        self.fall_speed = fall_speed
        self.respawn_delay = respawn_delay
        self.initial_position = pygame.Vector2(position)
        self.falling = False
        self.hidden = False
        self.respawn_timer = 0.0

        if self.sprite_manager is None:
            raise ValueError("sprite_manager is required for FallingPlatform")

        off_frame = pygame.image.load(Sprites.FALLING_PLATFORM_OFF).convert_alpha()
        off_frame = pygame.transform.scale2x(off_frame)

        frames = self.sprite_manager.get_sheet(
            Sprites.FALLING_PLATFORM_ON,
            FallingPlatform.FRAME_WIDTH,
            FallingPlatform.FRAME_HEIGHT,
            FallingPlatform.FRAME_COUNT,
        )
        frames = [pygame.transform.scale2x(frame) for frame in frames]
        if not frames:
            frames = [off_frame]

        self.animation.add_state("idle", frames, speed=0.08, loop=True)
        self.animation.add_state("off", [off_frame], speed=1.0, loop=True)
        self.animation.set_state("idle")

    def get_collision_rect(self):
        if self.hidden or self.falling:
            return None
        return (self.position.x, self.position.y, self.width, self.height)

    def is_player_on_top(self, player, tolerance=2):
        player_left, player_top, player_width, player_height = player.get_collision_rect()
        player_right = player_left + player_width
        player_bottom = player_top + player_height
        within_x = player_right >= self.position.x and player_left <= self.position.x + self.width
        touching_top = abs(player_bottom - self.position.y) <= tolerance
        return within_x and touching_top

    def is_player_underneath(self, player, tolerance=2):
        player_left, player_top, player_width, player_height = player.get_collision_rect()
        player_right = player_left + player_width
        within_x = player_right >= self.position.x and player_left <= self.position.x + self.width
        touching_bottom = abs(player_top - (self.position.y + self.height)) <= tolerance
        return within_x and touching_bottom

    def trigger_fall(self):
        if self.falling or self.hidden:
            return
        self.falling = True
        self.animation.set_state("off")

    def apply_effects(self, player):
        if self.hidden:
            return
        if not self.falling and self.is_player_on_top(player):
            self.trigger_fall()

    def update(self, dt, screen_height=None):
        if self.hidden:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.hidden = False
                self.falling = False
                self.position.update(self.initial_position)
                self.animation.set_state("idle")
            return

        if self.falling:
            self.position.y += self.fall_speed * dt
            if screen_height is not None and self.position.y > screen_height:
                self.hidden = True
                self.respawn_timer = self.respawn_delay
            return

        super().update(dt)

    def render(self, screen):
        if self.hidden:
            return
        if self.image is None:
            return
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
