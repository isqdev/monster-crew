import pygame

from core.GameObject import DynamicObject
from collision.Collision import TerrainCollision

class Character(DynamicObject):
    def __init__(self, position, collider_size, floor_y, gravity=1400, jump_speed=600, move_speed=320, color=(220, 40, 40), left_wall=0, right_wall=None, sprite_manager=None, animations=None, platforms=None):
        super().__init__("ball", position, sprite_manager=sprite_manager, animations=animations)
        self.collider_size = pygame.Vector2(collider_size)
        self.width = self.collider_size.x
        self.height = self.collider_size.y
        self.floor_y = floor_y
        self.gravity = gravity
        self.jump_speed = jump_speed
        self.move_speed = move_speed
        self.color = color
        self.on_ground = False
        self.sprite_scale = 1
        self.facing = 1
        self.facing_multiplier = 1
        self.collision_mass = 1
        self.mask_collision_enabled = True
        self.terrain = TerrainCollision(floor_y, left_wall=left_wall, right_wall=right_wall, platforms=platforms)

    def physics(self, dt):
        self.velocity.y += self.gravity * dt
        self.position += self.velocity * dt
        self.terrain.resolve(self)

    def get_collision_rect(self):
        top_left = self.position - self.collider_size / 2
        return (top_left.x, top_left.y, self.collider_size.x, self.collider_size.y)

    def get_render_image(self):
        if self.image is None:
            return None

        scale = self.sprite_scale
        image = self.image
        if scale != 1:
            image = pygame.transform.scale(
                image,
                (int(image.get_width() * scale), int(image.get_height() * scale)),
            )
        if self.facing * self.facing_multiplier == -1:
            image = pygame.transform.flip(image, True, False)
        return image

    def get_mask(self):
        image = self.get_render_image()
        if image is None:
            return None
        return pygame.mask.from_surface(image)

    def get_mask_position(self):
        image = self.get_render_image()
        if image is None:
            left, top, width, height = self.get_collision_rect()
            return pygame.Vector2(left, top)
        rect = image.get_rect(center=(int(self.position.x), int(self.position.y)))
        return pygame.Vector2(rect.topleft)

    def render(self, screen):
        if self.image:
            if self.velocity.x < 0:
                self.facing = -1
            elif self.velocity.x > 0:
                self.facing = 1

            image = self.get_render_image()
            rect = image.get_rect(center=(int(self.position.x), int(self.position.y)))
            screen.blit(image, rect.topleft)
            return

        rect = pygame.Rect(self.get_collision_rect())
        pygame.draw.rect(screen, self.color, rect)
