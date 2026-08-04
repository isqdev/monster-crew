import pygame

from constants.paths import WorldProps
from core.GameObject import StaticObject


class Finish(StaticObject):
    """Visual end-of-level marker placed by the TMX map."""

    FRAME_SIZE = 64
    SCALE = 2
    WIDTH = FRAME_SIZE * SCALE
    HEIGHT = FRAME_SIZE * SCALE

    def __init__(self, position, sprite_manager=None):
        super().__init__("finish", position, sprite_manager=sprite_manager)
        self.collision_enabled = False
        self.solid = False
        frame = pygame.image.load(WorldProps.END).convert_alpha()
        self.image = pygame.transform.scale_by(frame, self.SCALE)
        self.width, self.height = self.image.get_size()

    def overlaps(self, player):
        return pygame.Rect(self.position.x, self.position.y, self.width, self.height).colliderect(
            pygame.Rect(player.get_collision_rect())
        )

    def render(self, screen):
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
