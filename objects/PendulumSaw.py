import math
import pygame

from constants.paths import Sprites
from constants.paths import Tiles
from objects.Saw import Saw


class PendulumSaw(Saw):
    def __init__(self, pivot, sprite_manager=None, length_blocks=3, amplitude_degrees=30, speed=1.2):
        super().__init__(pivot, sprite_manager=sprite_manager)
        self.pivot = pygame.Vector2(pivot)
        self.length = Tiles.GRASS.height * 2 * length_blocks
        self.amplitude = math.radians(amplitude_degrees)
        self.speed = speed
        self.start_time = pygame.time.get_ticks()

        chain = pygame.image.load(Sprites.SAW_CHAIN).convert_alpha()
        self.chain_image = pygame.transform.scale2x(chain)

        self._update_position(0.0)

    def _update_position(self, angle):
        center = self.pivot + pygame.Vector2(math.sin(angle), math.cos(angle)) * self.length
        self.position = center - pygame.Vector2(self.width / 2, self.height / 2)

    def update(self, dt):
        elapsed = (pygame.time.get_ticks() - self.start_time) / 1000.0
        angle = self.amplitude * math.sin(elapsed * self.speed)
        self._update_position(angle)
        super().update(dt)

    def render(self, screen):
        if self.image is None:
            return
        center = pygame.Vector2(self.position.x + self.width / 2, self.position.y + self.height / 2)
        direction = center - self.pivot
        distance = direction.length()
        if distance == 0:
            screen.blit(self.image, (int(self.position.x), int(self.position.y)))
            return

        direction /= distance
        base_angle = math.degrees(math.atan2(direction.y, direction.x))
        chain_rotated = pygame.transform.rotate(self.chain_image, base_angle - 90)
        segment_len = chain_rotated.get_height()

        if distance <= segment_len:
            segment_pos = self.pivot + direction * (distance / 2)
            draw_position = segment_pos - pygame.Vector2(chain_rotated.get_width() / 2, chain_rotated.get_height() / 2)
            screen.blit(chain_rotated, (int(draw_position.x), int(draw_position.y)))
        else:
            segments = int(distance // segment_len)
            for i in range(segments):
                segment_pos = self.pivot + direction * (segment_len * i)
                draw_position = segment_pos - pygame.Vector2(chain_rotated.get_width() / 2, chain_rotated.get_height() / 2)
                screen.blit(chain_rotated, (int(draw_position.x), int(draw_position.y)))

            end_pos = self.pivot + direction * (distance - segment_len * 0.5)
            end_x = int(end_pos.x - chain_rotated.get_width() / 2)
            end_y = int(end_pos.y - chain_rotated.get_height() / 2)
            screen.blit(chain_rotated, (end_x, end_y))

        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
