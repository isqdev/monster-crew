import pygame

from characters.Player import Player, Character
from characters.Bunny import Bunny
from characters.Chicken import Chicken
from characters.AngryPig import AngryPig
from characters.Duck import Duck
from characters.Ghost import Ghost
from characters.Slime import Slime
from characters.Radish import Radish
from collision.Collision import EntityCollision, MaskCollision
from constants.paths import Backgrounds
from core.GameObject import StaticObject, Sprite
from core.GameScene import GameScene
from core.SpriteManager import SpriteManager
from constants.paths import MenuButtons, Tiles
from objects.Fan import Fan
from objects.Saw import Saw
from objects.Trampoline import Trampoline
from objects.FallingPlatform import FallingPlatform
from objects.PendulumSaw import PendulumSaw
from objects.Spikes import Spikes

"""
É a classe que representa o mundo do jogo. Ela contém os objetos, gerencia a física, colisões, e todos os aspectos do jogo.
A cada frame, chama as funções de todos seus objetos (GameObject) ativos.

Alguns jogos podem possuir mais de um GameWorld. Por exemplo, um RPG de turnos poderia ter um GameWorld para
descrever o jogo quando o jogador se movimenta pelo mapa, e um GameWorld para as batalhas.
O GameWorld pode ser até derivado de uma classe abstrata GameScene, esta última implementando
uma interface genérica tanto para mundos de jogo, como para menus. Nesse caso, a GameManager
se comunicaria apenas com a GameScene.
"""
class Floor(StaticObject):
    def __init__(self, position, width, height, color=(40, 40, 40), sprite_manager=None):
        super().__init__("floor", position, sprite_manager=sprite_manager)
        self.width = width
        self.height = height
        self.color = color
        self.tile = Tiles.GRASS
        self.tileset = pygame.image.load(Tiles.FILE).convert_alpha()
        source_rect = pygame.Rect(self.tile.x, self.tile.y, self.tile.width, self.tile.height)
        tile_surface = self.tileset.subsurface(source_rect).copy()
        self.tile_sprite = Sprite(pygame.transform.scale2x(tile_surface))

    def render(self, screen):
        tile_w = self.tile.width * 2
        tile_h = self.tile.height * 2
        tiles_x = max(1, int(self.width // tile_w) + 1)
        tiles_y = max(1, int(self.height // tile_h) + 1)
        for ty in range(tiles_y):
            for tx in range(tiles_x):
                draw_position = self.position + pygame.Vector2(tx * tile_w, ty * tile_h)
                self.tile_sprite.render(screen, (int(draw_position.x), int(draw_position.y)))


class GameWorld(GameScene):
    BUTTON_MARGIN = 16
    BUTTON_SCALE = 2

    def __init__(self, width, height, next_track_callback=None, current_track_name_callback=None):
        self.screen_width = width
        self.width = width * 3
        self.height = height
        self.objects = []
        self.sprite_manager = SpriteManager()
        self.ui_font = pygame.font.SysFont(None, 24)
        self.camera = pygame.Vector2(0, 0)
        self.camera_margin = self.screen_width * 0.1
        self.world_surface = pygame.Surface((self.width, self.height))
        self.background_tile = pygame.image.load(Backgrounds.BLUE).convert()
        self.enemies = []
        self.next_track_callback = next_track_callback
        self.current_track_name_callback = current_track_name_callback
        next_button_image = pygame.image.load(MenuButtons.NEXT).convert_alpha()
        self.next_track_button = pygame.transform.scale_by(next_button_image, GameWorld.BUTTON_SCALE)
        self.next_track_button_rect = self.next_track_button.get_rect(
            topleft=(GameWorld.BUTTON_MARGIN, GameWorld.BUTTON_MARGIN)
        )

        tile_size = Tiles.GRASS.height * 2
        floor_height = tile_size
        floor_y = height - floor_height
        self.tile_size = tile_size
        self.floor_y = floor_y
        floor_position = pygame.Vector2(0, floor_y)
        self.floor = Floor(floor_position, self.width, floor_height, sprite_manager=self.sprite_manager)
        fan_position = pygame.Vector2(1260, floor_y - Fan.HEIGHT)
        self.fan = Fan(fan_position, sprite_manager=self.sprite_manager)

        spikes_before_position = pygame.Vector2(420, floor_y)
        self.spikes_before_fan = Spikes(spikes_before_position)
        self.spikes_before_fan.position.y = floor_y - self.spikes_before_fan.height

        saw_position = pygame.Vector2(1040, floor_y)
        self.saw = Saw(saw_position, sprite_manager=self.sprite_manager)
        self.saw.position.y = floor_y - self.saw.height

        trampoline_position = pygame.Vector2(1500, floor_y - Trampoline.HEIGHT)
        self.trampoline = Trampoline(trampoline_position, sprite_manager=self.sprite_manager)

        falling_position = pygame.Vector2(
            2080,
            floor_y - FallingPlatform.HEIGHT - tile_size * 2.1,
        )
        self.falling_platform = FallingPlatform(falling_position, sprite_manager=self.sprite_manager)

        pendulum_pivot = pygame.Vector2(2860, floor_y - tile_size * 3.7)
        self.pendulum_saw = PendulumSaw(pendulum_pivot, sprite_manager=self.sprite_manager)

        spikes_position = pygame.Vector2(3200, floor_y)
        self.spikes = Spikes(spikes_position)
        self.spikes.position.y = floor_y - self.spikes.height

        player_size = Player.SOLID_COLLIDER_SIZE
        player_position = pygame.Vector2(180, floor_y - player_size.y / 2)
        self.ball = Player(
            player_position,
            player_size,
            floor_y,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        enemy_positions = self.get_enemy_positions()

        chicken_size = pygame.Vector2(Chicken.FRAME_WIDTH, Chicken.FRAME_HEIGHT) * Chicken.SPRITE_SCALE
        chicken_position = pygame.Vector2(enemy_positions[0], floor_y - chicken_size.y / 2)
        self.chicken = Chicken(
            chicken_position,
            floor_y,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        angry_size = pygame.Vector2(AngryPig.FRAME_WIDTH - 8, AngryPig.FRAME_HEIGHT - 2) * AngryPig.SPRITE_SCALE
        angry_position = pygame.Vector2(
            enemy_positions[1],
            floor_y - angry_size.y / 2,
        )
        self.angry_pig = AngryPig(
            angry_position,
            floor_y,
            patrol_left=max(0, angry_position.x - tile_size * 1.5),
            patrol_right=min(self.width, angry_position.x + tile_size * 1.5),
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        bunny_size = pygame.Vector2(Bunny.FRAME_WIDTH - 8, Bunny.FRAME_HEIGHT - 4) * Bunny.SPRITE_SCALE
        self.bunny = Bunny(
            pygame.Vector2(enemy_positions[2], floor_y - bunny_size.y / 2),
            floor_y,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        ghost_size = pygame.Vector2(Ghost.FRAME_WIDTH - 10, Ghost.FRAME_HEIGHT - 2) * Ghost.SPRITE_SCALE
        ghost_position = pygame.Vector2(enemy_positions[3], floor_y - ghost_size.y / 2 - tile_size * 0.6)
        self.ghost = Ghost(
            ghost_position,
            floor_y,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        slime_size = pygame.Vector2(Slime.FRAME_WIDTH - 10, Slime.FRAME_HEIGHT - 4) * Slime.SPRITE_SCALE
        self.slime = Slime(
            pygame.Vector2(enemy_positions[4], floor_y - slime_size.y / 2),
            floor_y,
            patrol_left=max(0, enemy_positions[4] - tile_size),
            patrol_right=min(self.width, enemy_positions[4] + tile_size),
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        radish_size = pygame.Vector2(Radish.FRAME_WIDTH - 6, Radish.FRAME_HEIGHT - 4) * Radish.SPRITE_SCALE
        self.radish = Radish(
            pygame.Vector2(enemy_positions[5], floor_y - radish_size.y / 2),
            floor_y,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        duck_size = pygame.Vector2(Duck.FRAME_WIDTH - 8, Duck.FRAME_HEIGHT - 4) * Duck.SPRITE_SCALE
        self.duck = Duck(
            pygame.Vector2(enemy_positions[6], floor_y - duck_size.y / 2),
            floor_y,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
        )

        self.enemies = [
            self.chicken,
            self.angry_pig,
            self.bunny,
            self.ghost,
            self.slime,
            self.radish,
            self.duck,
        ]

        self.add_object(self.floor)
        self.add_object(self.fan)
        self.add_object(self.spikes_before_fan)
        self.add_object(self.saw)
        self.add_object(self.trampoline)
        self.add_object(self.falling_platform)
        self.add_object(self.pendulum_saw)
        self.add_object(self.spikes)
        for enemy in self.enemies:
            self.add_object(enemy)
        self.add_object(self.ball)

    def add_object(self, obj):
        self.objects.append(obj)

    def get_enemy_positions(self):
        usable_start = 680
        usable_end = self.width - 420
        enemy_count = 7
        spacing = (usable_end - usable_start) / (enemy_count - 1)
        return [usable_start + spacing * index for index in range(enemy_count)]

    def build_terrain_platforms(self):
        platforms = []
        dynamic_platforms = [
            self.fan.get_collision_rect(),
            self.trampoline.get_collision_rect(),
            self.falling_platform.get_collision_rect(),
        ]
        for platform_rect in dynamic_platforms:
            if platform_rect is not None:
                platforms.append(platform_rect)
        return platforms

    def refresh_terrain_collision(self):
        terrain_platforms = self.build_terrain_platforms()
        for entity in [self.ball, *self.enemies]:
            if entity.active:
                entity.terrain.platforms = terrain_platforms

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.next_track_button_rect.collidepoint(event.pos):
                if self.next_track_callback is not None:
                    self.next_track_callback()
                return
        for obj in self.objects:
            if obj.active:
                obj.handle_event(event)

    def update(self, dt):
        keys = pygame.key.get_pressed()
        if self.ball.active:
            self.ball.handle_input(keys)

        for enemy in self.enemies:
            if enemy.active:
                enemy.update_ai(self.ball, dt)

        self.refresh_terrain_collision()

        for obj in self.objects:
            if obj.active:
                obj.physics(dt)

        if self.ball.active:
            self.handle_player_mask_contacts()

        EntityCollision.resolve(self.objects)

        if self.ball.active:
            self.fan.apply_effect(self.ball)
            self.trampoline.apply_effect(self.ball)
            self.falling_platform.apply_effects(self.ball)

        if self.ball.active:
            platform_rect = self.falling_platform.get_collision_rect()
            if platform_rect is not None and self.falling_platform.is_player_underneath(self.ball):
                self.ball.take_damage(1)

        for obj in self.objects:
            if obj.active:
                if obj is self.falling_platform:
                    obj.update(dt, screen_height=self.height)
                else:
                    obj.update(dt)
        self.update_camera()

    def render(self, screen):
        tile_width = self.background_tile.get_width()
        tile_height = self.background_tile.get_height()
        tiles_x = max(1, self.width // tile_width)
        tiles_y = max(1, -(-self.height // tile_height))

        for tile_y in range(tiles_y):
            for tile_x in range(tiles_x):
                self.world_surface.blit(
                    self.background_tile,
                    (tile_x * tile_width, tile_y * tile_height),
                )
        for obj in self.objects:
            if obj.active:
                obj.render(self.world_surface)

        screen.blit(self.world_surface, (-int(self.camera.x), -int(self.camera.y)))

        if self.ball.active and self.ball.health_display_timer > 0:
            text = f"{self.ball.health}/{self.ball.max_health}"
            surface = self.ui_font.render(text, True, (20, 20, 20))
            position = (
                int(self.ball.position.x - self.camera.x),
                int(self.ball.position.y - self.camera.y - self.ball.height / 2 - 20),
            )
            screen.blit(surface, position)

        screen.blit(self.next_track_button, self.next_track_button_rect.topleft)

        if self.current_track_name_callback is not None:
            track_name = self.current_track_name_callback()
            track_surface = self.ui_font.render(track_name, True, (20, 20, 20))
            track_position = (
                self.next_track_button_rect.right + 12,
                self.next_track_button_rect.centery - track_surface.get_height() // 2,
            )
            screen.blit(track_surface, track_position)

    def update_camera(self):
        player_screen_x = self.ball.position.x - self.camera.x

        if player_screen_x > self.screen_width - self.camera_margin:
            self.camera.x += player_screen_x - (self.screen_width - self.camera_margin)
        elif player_screen_x < self.camera_margin:
            self.camera.x -= self.camera_margin - player_screen_x

        self.camera.x = max(0, min(self.camera.x, self.width - self.screen_width))

    def handle_player_mask_contacts(self):
        contact_objects = [
            self.spikes_before_fan,
            self.saw,
            self.pendulum_saw,
            self.spikes,
        ]

        for enemy in self.enemies:
            if enemy.active:
                contact_objects.append(enemy)

        for obj in contact_objects:
            if not obj.active or not MaskCollision.overlaps(self.ball, obj):
                continue

            knockback = self.get_contact_direction(self.ball, obj)
            block_size = Tiles.GRASS.height * 2
            self.ball.take_damage(
                getattr(obj, "contact_damage", 1),
                knockback=knockback,
                knockback_distance=block_size * getattr(obj, "contact_knockback_blocks", 2),
                knockback_duration=getattr(obj, "contact_knockback_duration", 0.25),
                knockback_up_distance=block_size * getattr(obj, "contact_knockback_up_blocks", 0.9),
            )

            if obj in self.enemies and hasattr(obj, "on_hit_player"):
                obj.on_hit_player()

    def get_contact_direction(self, target, source):
        source_rect = source.get_collision_rect()
        if source_rect is None:
            offset = target.position - source.position
        else:
            source_center = pygame.Vector2(source_rect[0] + source_rect[2] / 2, source_rect[1] + source_rect[3] / 2)
            offset = target.position - source_center

        if offset.length_squared() == 0:
            return pygame.Vector2(1.0, -1.0)
        return offset.normalize()
