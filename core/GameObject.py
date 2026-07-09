import pygame
from core.Animation import AnimationController, AnimationConfig

"""
 Classe abstrata que contém um objeto genérico, com funções virtuais (polimórficas) para renderização,
 processamento de física, atualização do objeto, processamento de eventos (se necessário), etc.
Sendo a GameObject uma classe abstrata, é necessário criar uma hierarquia a partir dela.
Por exemplo, podemos herdar dela uma classe StaticObject para objetos estáticos do cenário e uma
classe DynamicObject para objetos dinâmicos do cenário. Atributos como velocidade poderiam pertencer somente ao DynamicObject.
Poderia haver uma class	e Character herdando de DynamicObject implementando coisas comuns a todos os personagens do jogo.
A classe Player e a classe Enemy poderiam herdar de Character.
"""

class Sprite:
    def __init__(self, image, source_rect=None, size=None):
        self.image = image
        self.source_rect = source_rect
        if size is not None:
            self.image = pygame.transform.scale(self.image, size)
            self.source_rect = None

    def render(self, screen, position):
        if self.source_rect:
            screen.blit(self.image, position, self.source_rect)
        else:
            screen.blit(self.image, position)


class GameObject:
    def __init__(self, name, position=None, sprite_manager=None):
        self.name = name
        self.position = pygame.Vector2((0, 0) if position is None else position)
        self.active = True
        self.collision_enabled = True
        self.mask_collision_enabled = False
        self.solid = True
        self.collision_mass = 0
        self.sprite = None
        self.image = None
        self.sprite_manager = sprite_manager

    def set_sprite(self, sprite):
        self.sprite = sprite

    def handle_event(self, event):
        pass

    def physics(self, dt):
        pass

    def update(self, dt):
        pass

    def render(self, screen):
        if self.sprite:
            self.sprite.render(screen, (int(self.position.x), int(self.position.y)))

    def get_collision_rect(self):
        return None

    def get_mask(self):
        if self.image is None:
            return None
        return pygame.mask.from_surface(self.image)

    def get_mask_position(self):
        return pygame.Vector2(self.position)


class StaticObject(GameObject):
    def __init__(self, name, position=None, sprite_manager=None):
        super().__init__(name, position, sprite_manager=sprite_manager)


class DynamicObject(GameObject):
    def __init__(self, name, position=None, sprite_manager=None, animations: dict[str, AnimationConfig] | None = None):
        super().__init__(name, position, sprite_manager=sprite_manager)
        self.velocity = pygame.Vector2(0, 0)
        self.knockback_multiplier = 1.0
        self.knockback_resistance = 0.0
        self.animation = AnimationController()

        animations = animations or {}
        if animations and self.sprite_manager is None:
            raise ValueError("sprite_manager is required when animations are provided")

        for state, config in animations.items():
            frames = self.sprite_manager.get_sheet(
                config.path,
                config.frame_width,
                config.frame_height,
                config.frame_count,
            )
            self.animation.add_state(state, frames, speed=config.speed, loop=config.loop)

        if "idle" in animations:
            self.animation.set_state("idle")

    def apply_knockback(self, direction, strength):
        knockback = pygame.Vector2(direction)
        if knockback.length_squared() == 0:
            return
        force = max(0.0, strength * self.knockback_multiplier - self.knockback_resistance)
        self.velocity += knockback.normalize() * force

    def update(self, dt):
        self.image = self.animation.update()
