import pygame

from constants.paths import Sprites
from core.GameObject import StaticObject


class Spikes(StaticObject):
    SCALE = 2

    def __init__(self, position, sprite_manager=None):
        super().__init__("spikes", position, sprite_manager=sprite_manager)
        self.collision_enabled = False
        self.solid = False
        self.mask_collision_enabled = True
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.0
        self.contact_knockback_up_blocks = 1.3
        self.contact_knockback_duration = 0.24
        image = pygame.image.load(Sprites.SPIKES).convert_alpha()
        image = pygame.transform.scale2x(image)
        self.sprite = None
        self.image = image
        self.width, self.height = image.get_size()

    def get_collision_rect(self):
        return (self.position.x, self.position.y, self.width, self.height)

    def render(self, screen):
        if self.image is None:
            return
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))

