import pygame

from constants.paths import WorldProps
from core.GameObject import StaticObject


class Checkpoint(StaticObject):
    FRAME_SIZE = 64
    SCALE = 2
    WIDTH = FRAME_SIZE * SCALE
    HEIGHT = FRAME_SIZE * SCALE

    def __init__(self, position, respawn_position, sprite_manager=None):
        super().__init__("checkpoint", position, sprite_manager=sprite_manager)
        self.collision_enabled = False
        self.solid = False
        self.activated = False
        self.respawn_position = pygame.Vector2(respawn_position)

        sheet = pygame.image.load(WorldProps.FINISH).convert_alpha()
        frame = sheet.subsurface((0, 0, self.FRAME_SIZE, self.FRAME_SIZE)).copy()
        self.image = pygame.transform.scale_by(frame, self.SCALE)
        self.width, self.height = self.image.get_size()

    def overlaps(self, player):
        return player.position.x >= self.position.x + self.width / 2

    def render(self, screen):
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
