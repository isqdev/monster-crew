import pygame

from constants.paths import Sprites
from core.GameObject import DynamicObject


class Saw(DynamicObject):
    SCALE = 2
    FRAME_SIZE = 38

    def __init__(self, position, sprite_manager=None):
        super().__init__("saw", position, sprite_manager=sprite_manager, animations=None)
        self.mask_collision_enabled = True
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.6
        self.contact_knockback_up_blocks = 1.1
        self.contact_knockback_duration = 0.24

        if self.sprite_manager is None:
            raise ValueError("sprite_manager is required for Saw")

        off_frame = pygame.image.load(Sprites.SAW_OFF).convert_alpha()
        off_frame = pygame.transform.scale2x(off_frame)

        frames = self.sprite_manager.get_sheet(
            Sprites.SAW_ON,
            Saw.FRAME_SIZE,
            Saw.FRAME_SIZE,
            None,
        )
        frames = [pygame.transform.scale2x(frame) for frame in frames]

        if not frames:
            frames = [off_frame]

        self.width, self.height = frames[0].get_size()
        self.animation.add_state("spin", frames, speed=0.05, loop=True)
        self.animation.set_state("spin")

    def get_collision_rect(self):
        return (self.position.x, self.position.y, self.width, self.height)

    def render(self, screen):
        if self.image is None:
            return
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
