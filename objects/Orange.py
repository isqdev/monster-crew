import pygame

from constants.paths import WorldProps
from core.GameObject import DynamicObject


class Orange(DynamicObject):
    FRAME_SIZE = 32
    SCALE = 2
    WIDTH = FRAME_SIZE * SCALE
    HEIGHT = FRAME_SIZE * SCALE
    IDLE_FRAMES = 17
    COLLECTED_FRAMES = 6

    def __init__(self, position, sprite_manager=None):
        super().__init__("orange", position, sprite_manager=sprite_manager, animations=None)
        if sprite_manager is None:
            raise ValueError("sprite_manager is required for Orange")

        idle_frames = sprite_manager.get_sheet(
            WorldProps.ORANGE,
            self.FRAME_SIZE,
            self.FRAME_SIZE,
            self.IDLE_FRAMES,
        )
        collected_frames = sprite_manager.get_sheet(
            WorldProps.FRUIT_COLLECTED,
            self.FRAME_SIZE,
            self.FRAME_SIZE,
            self.COLLECTED_FRAMES,
        )
        idle_frames = [pygame.transform.scale_by(frame, self.SCALE) for frame in idle_frames]
        collected_frames = [pygame.transform.scale_by(frame, self.SCALE) for frame in collected_frames]
        self.animation.add_state("idle", idle_frames, speed=0.08, loop=True)
        self.animation.add_state("collected", collected_frames, speed=0.055, loop=False)
        self.animation.set_state("idle")
        self.image = self.animation.update()
        self.width = self.WIDTH
        self.height = self.HEIGHT
        self.collision_enabled = False
        self.solid = False
        self.mask_collision_enabled = True
        self.collected = False
        self.collected_timer = 0.0

    def collect(self, player):
        if self.collected:
            return False
        player_mask = player.get_mask()
        orange_mask = self.get_mask()
        if player_mask is None or orange_mask is None:
            return False
        offset = self.get_mask_position() - player.get_mask_position()
        if player_mask.overlap(orange_mask, (int(offset.x), int(offset.y))) is None:
            return False
        self.collected = True
        self.collected_timer = self.COLLECTED_FRAMES * 0.055
        self.animation.set_state("collected", force=True)
        return True

    def reset(self):
        self.active = True
        self.collected = False
        self.collected_timer = 0.0
        self.animation.set_state("idle", force=True)
        self.image = self.animation.update()

    def update(self, dt):
        self.image = self.animation.update()
        if self.collected:
            self.collected_timer = max(0.0, self.collected_timer - dt)
            if self.collected_timer == 0:
                self.active = False

    def get_collision_rect(self):
        return (self.position.x, self.position.y, self.width, self.height)

    def render(self, screen):
        if self.image is not None:
            screen.blit(self.image, (int(self.position.x), int(self.position.y)))
