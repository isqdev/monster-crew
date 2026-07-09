import pygame

from constants.paths import Sprites
from constants.paths import Tiles
from core.Animation import AnimationConfig
from core.GameObject import DynamicObject


class Fan(DynamicObject):
    FRAME_WIDTH = 24
    FRAME_HEIGHT = 8
    SCALE = 2
    WIDTH = FRAME_WIDTH * SCALE
    HEIGHT = FRAME_HEIGHT * SCALE
    BLOCK_SIZE = Tiles.GRASS.height * 2
    LIFT_BLOCKS = 3
    LIFT_HEIGHT = BLOCK_SIZE * LIFT_BLOCKS

    ANIMATIONS: dict[str, AnimationConfig] = {
        "on": AnimationConfig(
            path=Sprites.FAN,
            frame_width=FRAME_WIDTH,
            frame_height=FRAME_HEIGHT,
            frame_count=None,
            speed=0.08,
            loop=True,
        )
    }

    def __init__(self, position, sprite_manager=None, lift_speed=300):
        super().__init__("fan", position, sprite_manager=sprite_manager, animations=None)
        self.width = Fan.WIDTH
        self.height = Fan.HEIGHT
        self.lift_speed = lift_speed

        if self.sprite_manager is None:
            raise ValueError("sprite_manager is required for Fan")

        config = Fan.ANIMATIONS["on"]
        frames = self.sprite_manager.get_sheet(
            config.path,
            config.frame_width,
            config.frame_height,
            config.frame_count,
        )
        frames = [pygame.transform.scale2x(frame) for frame in frames]
        self.animation.add_state("on", frames, speed=config.speed, loop=config.loop)
        self.animation.set_state("on")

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
        player_left, player_top, player_width, player_height = player.get_collision_rect()
        player_right = player_left + player_width
        player_bottom = player_top + player_height
        within_x = player_right >= self.position.x and player_left <= self.position.x + self.width
        above_fan = player_bottom <= self.position.y
        if within_x and above_fan:
            target_bottom = self.position.y - Fan.LIFT_HEIGHT
            if player_bottom <= target_bottom:
                player.position.y = target_bottom - player_height / 2
                player.velocity.y = 0
            else:
                player.velocity.y = min(player.velocity.y, -self.lift_speed)
            player.on_ground = False
            return

        if self.is_player_on_top(player):
            player.velocity.y = min(player.velocity.y, -self.lift_speed)
            player.on_ground = False

    def render(self, screen):
        if self.image is None:
            return
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
