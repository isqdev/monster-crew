import pygame

from core.GameObject import DynamicObject


class EnemyProjectile(DynamicObject):
    def __init__(self, position, velocity, image_path, max_distance=560):
        super().__init__("enemy_projectile", position)
        self.velocity = pygame.Vector2(velocity)
        self.start_position = pygame.Vector2(position)
        self.max_distance = max_distance
        self.collision_enabled = False
        self.solid = False
        self.mask_collision_enabled = True
        self.contact_damage = 1
        self.contact_knockback_blocks = 2.2
        self.contact_knockback_up_blocks = 0.8
        self.contact_knockback_duration = 0.22
        self.destroy_on_contact = True

        image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale_by(image, 2)
        if self.velocity.x < 0:
            self.image = pygame.transform.flip(self.image, True, False)
        self.width, self.height = self.image.get_size()

    def physics(self, dt):
        self.position += self.velocity * dt
        if self.position.distance_to(self.start_position) >= self.max_distance:
            self.active = False

    def get_collision_rect(self):
        return (self.position.x, self.position.y, self.width, self.height)

    def update(self, dt):
        # Projectiles use a single static image. DynamicObject.update() would
        # replace it with AnimationController.update(), which is None because
        # no animation states are registered for this object.
        pass

    def render(self, screen):
        if self.image is None:
            return
        screen.blit(self.image, (int(self.position.x), int(self.position.y)))
