import math
from pathlib import Path

import pygame

from characters.AngryPig import AngryPig
from characters.Bat import Bat
from characters.Bee import Bee
from characters.Bunny import Bunny
from characters.Chameleon import Chameleon
from characters.Chicken import Chicken
from characters.Duck import Duck
from characters.Ghost import Ghost
from characters.Plant import Plant
from characters.Player import Player
from characters.Radish import Radish
from characters.Rino import Rino
from characters.Slime import Slime
from characters.Trunk import Trunk
from collision.Collision import EntityCollision, MaskCollision
from constants.paths import Backgrounds, MenuButtons, Tiles, WorldProps
from core.GameObject import StaticObject, Sprite
from core.GameScene import GameScene
from core.SpriteManager import SpriteManager
from core.TmxMap import TmxMap
from objects.Checkpoint import Checkpoint
from objects.FallingPlatform import FallingPlatform
from objects.Fan import Fan
from objects.Finish import Finish
from objects.Orange import Orange
from objects.PendulumSaw import PendulumSaw
from objects.Saw import Saw
from objects.Spikes import Spikes
from objects.Trampoline import Trampoline


class TmxTerrainBlock(StaticObject):
    """One horizontal run of tiles read from a solid TMX layer."""

    _image_cache = {}

    def __init__(self, position, width, height, tile, sprite_manager=None):
        super().__init__("terrain", position, sprite_manager=sprite_manager)
        self.width = width
        self.height = height
        self.tile = tile
        image = self._image_cache.get(tile.image_path)
        if image is None:
            image = pygame.image.load(tile.image_path).convert_alpha()
            self._image_cache[tile.image_path] = image
        source = pygame.Rect(tile.source_x, tile.source_y, tile.width, tile.height)
        self.tile_sprite = Sprite(image.subsurface(source).copy())

    def get_collision_rect(self):
        return (self.position.x, self.position.y, self.width, self.height)

    def render(self, screen):
        for y in range(0, int(self.height), self.tile.height):
            for x in range(0, int(self.width), self.tile.width):
                self.tile_sprite.render(screen, (int(self.position.x + x), int(self.position.y + y)))


class GameWorld(GameScene):
    BUTTON_MARGIN = 16
    BUTTON_SCALE = 2
    DEFAULT_MAP_PATH = Path(__file__).resolve().parents[1] / "catalog_map.tmx"

    ENEMY_TYPES = {
        "Chicken": Chicken,
        "AngryPig": AngryPig,
        "Bunny": Bunny,
        "Ghost": Ghost,
        "Slime": Slime,
        "Radish": Radish,
        "Duck": Duck,
        "Bee": Bee,
        "Plant": Plant,
        "Trunk": Trunk,
        "Chameleon": Chameleon,
        "Rino": Rino,
        "Bat": Bat,
    }

    def __init__(
        self,
        width,
        height,
        next_track_callback=None,
        current_track_name_callback=None,
        map_path=None,
    ):
        self.screen_width = width
        self.height = height
        self.map = TmxMap(map_path or self.DEFAULT_MAP_PATH)
        self.width = self.map.pixel_width
        self.tile_size = Tiles.GRASS.height * 2
        self.floor_y = None
        self.objects = []
        self.terrain = []
        self.enemies = []
        self.hazards = []
        self.fans = []
        self.trampolines = []
        self.falling_platforms = []
        self.checkpoints = []
        self.finish_markers = []
        self.oranges = []
        self.enemy_projectiles = []
        self.score = 0
        self.score_image_cache = {}
        self.game_complete = False
        self.sprite_manager = SpriteManager()
        self.ui_font = pygame.font.SysFont(None, 24)
        self.camera = pygame.Vector2()
        self.world_surface = pygame.Surface((self.width, self.height))
        self.next_track_callback = next_track_callback
        self.current_track_name_callback = current_track_name_callback

        self.background_tiles = {
            "brown": pygame.image.load(Backgrounds.BROWN).convert(),
            "blue": pygame.image.load(Backgrounds.BLUE).convert(),
        }
        self.background_tile = self.background_tiles["brown"]
        self.background_scroll_y = 0.0
        self.background_scroll_speed = 8.0

        self.heart_image = pygame.image.load(WorldProps.HEART).convert_alpha()
        orange_sheet = pygame.image.load(WorldProps.ORANGE).convert_alpha()
        self.score_orange_image = pygame.transform.scale_by(
            orange_sheet.subsurface((0, 0, Orange.FRAME_SIZE, Orange.FRAME_SIZE)),
            Orange.SCALE,
        )
        self.text_sprite_sheet = pygame.image.load(WorldProps.TEXT_WHITE).convert_alpha()
        trophy = pygame.image.load(WorldProps.END).convert_alpha()
        self.end_trophy_image = pygame.transform.scale_by(trophy, 3)
        restart = pygame.image.load(MenuButtons.RESTART).convert_alpha()
        self.restart_button = pygame.transform.scale_by(restart, 3)
        self.restart_button_rect = self.restart_button.get_rect(
            center=(self.screen_width // 2, self.height // 2 + 175)
        )

        self._load_map()

    def add_object(self, obj):
        self.objects.append(obj)
        return obj

    def _load_map(self):
        self._load_solid_layers()
        for map_object in self.map.objects:
            self._spawn_map_object(map_object)
        if not hasattr(self, "ball"):
            raise ValueError("TMX map must contain one object with type 'Player'")
        self.spawn_position = pygame.Vector2(self.ball.position)
        self.initial_spawn_position = pygame.Vector2(self.spawn_position)
        self.add_object(self.ball)

    def _load_solid_layers(self):
        for layer in self.map.layers:
            if layer.properties.get("collision") != "solid":
                continue
            self._add_terrain_layer(layer)

    def _add_terrain_layer(self, layer):
        """Merge only adjacent, equal TMX tiles; placement remains entirely in TMX."""
        for row in range(self.map.height):
            start = None
            previous_gid = None
            for column in range(self.map.width + 1):
                gid = layer.gids[row * self.map.width + column] if column < self.map.width else 0
                if gid and gid in self.map.tiles and gid == previous_gid:
                    continue
                if start is not None:
                    tile = self.map.tiles[previous_gid]
                    self._add_terrain_run(start, column - 1, row, tile)
                    start = None
                    previous_gid = None
                if gid and gid in self.map.tiles:
                    start = column
                    previous_gid = gid

    def _add_terrain_run(self, start_column, end_column, row, tile):
        terrain = TmxTerrainBlock(
            pygame.Vector2(start_column * self.map.tile_width, row * self.map.tile_height),
            (end_column - start_column + 1) * self.map.tile_width,
            self.map.tile_height,
            tile,
            sprite_manager=self.sprite_manager,
        )
        self.terrain.append(terrain)
        self.add_object(terrain)

    def _spawn_map_object(self, map_object):
        object_type = map_object.type
        if object_type == "" or object_type == "Hole":
            return
        if object_type == "Player":
            if hasattr(self, "ball"):
                raise ValueError("TMX map contains more than one Player object")
            self.ball = Player(
                pygame.Vector2(map_object.x, map_object.y - Player.SOLID_COLLIDER_SIZE.y / 2),
                Player.SOLID_COLLIDER_SIZE,
                None,
                left_wall=0,
                right_wall=self.width,
                sprite_manager=self.sprite_manager,
                platforms=self.build_terrain_platforms(),
            )
            return
        if object_type in self.ENEMY_TYPES:
            self._spawn_enemy(self.ENEMY_TYPES[object_type], map_object)
            return
        if object_type == "Spikes":
            spikes = Spikes(pygame.Vector2(0, 0), sprite_manager=self.sprite_manager)
            spikes.position.update(map_object.x - spikes.width / 2, map_object.y - spikes.height)
            self.hazards.append(spikes)
            self.add_object(spikes)
            return
        if object_type == "Saw":
            saw = Saw(pygame.Vector2(0, 0), sprite_manager=self.sprite_manager)
            saw.position.update(map_object.x - saw.width / 2, map_object.y - saw.height)
            self.hazards.append(saw)
            self.add_object(saw)
            return
        if object_type == "PendulumSaw":
            pivot = pygame.Vector2(
                map_object.properties.get("pivot_x", map_object.x),
                map_object.properties.get("pivot_y", map_object.y),
            )
            pendulum = PendulumSaw(
                pivot,
                sprite_manager=self.sprite_manager,
                length_blocks=int(map_object.properties.get("length_blocks", 3)),
                amplitude_degrees=float(map_object.properties.get("amplitude_degrees", 30)),
                speed=float(map_object.properties.get("speed", 1.2)),
            )
            self.hazards.append(pendulum)
            self.add_object(pendulum)
            return
        if object_type == "Fan":
            fan = Fan(
                pygame.Vector2(map_object.x - Fan.WIDTH / 2, map_object.y - Fan.HEIGHT),
                sprite_manager=self.sprite_manager,
            )
            self.fans.append(fan)
            self.add_object(fan)
            return
        if object_type == "Trampoline":
            trampoline = Trampoline(
                pygame.Vector2(map_object.x - Trampoline.WIDTH / 2, map_object.y - Trampoline.HEIGHT),
                sprite_manager=self.sprite_manager,
            )
            self.trampolines.append(trampoline)
            self.add_object(trampoline)
            return
        if object_type == "FallingPlatform":
            falling_platform = FallingPlatform(
                pygame.Vector2(map_object.x - FallingPlatform.WIDTH / 2, map_object.y),
                sprite_manager=self.sprite_manager,
            )
            self.falling_platforms.append(falling_platform)
            self.add_object(falling_platform)
            return
        if object_type == "Checkpoint":
            respawn_x = float(map_object.properties.get("respawn_x", map_object.x + self.tile_size * 3))
            respawn_floor_y = float(map_object.properties.get("respawn_y", map_object.y))
            checkpoint = Checkpoint(
                pygame.Vector2(
                    map_object.x - Checkpoint.WIDTH / 2,
                    map_object.y - Checkpoint.HEIGHT,
                ),
                pygame.Vector2(respawn_x, respawn_floor_y - Player.SOLID_COLLIDER_SIZE.y / 2),
                sprite_manager=self.sprite_manager,
            )
            self.checkpoints.append(checkpoint)
            self.add_object(checkpoint)
            return
        if object_type == "Orange":
            orange = Orange(
                pygame.Vector2(map_object.x - Orange.WIDTH / 2, map_object.y - Orange.HEIGHT),
                sprite_manager=self.sprite_manager,
            )
            self.oranges.append(orange)
            self.add_object(orange)
            return
        if object_type == "Finish":
            finish = Finish(
                pygame.Vector2(map_object.x - Finish.WIDTH / 2, map_object.y - Finish.HEIGHT),
                sprite_manager=self.sprite_manager,
            )
            self.finish_markers.append(finish)
            self.add_object(finish)
            return
        raise ValueError(f"Unsupported TMX object type '{object_type}' in object '{map_object.name}'")

    def _spawn_enemy(self, enemy_type, map_object):
        if enemy_type in (Ghost, Bee, Bat):
            position = pygame.Vector2(map_object.x, map_object.y)
        else:
            collider_size = {
                Chicken: pygame.Vector2(64, 68),
                AngryPig: pygame.Vector2(56, 56),
                Bunny: pygame.Vector2(52, 80),
                Slime: pygame.Vector2(68, 52),
                Radish: pygame.Vector2(48, 68),
                Duck: pygame.Vector2(56, 64),
                Plant: pygame.Vector2(58, 68),
                Trunk: pygame.Vector2(76, 54),
                Chameleon: pygame.Vector2(72, 58),
                Rino: pygame.Vector2(86, 56),
            }[enemy_type]
            position = pygame.Vector2(map_object.x, map_object.y - collider_size.y / 2)

        extra = {}
        if enemy_type in (Slime, Trunk, Chameleon, Rino):
            extra["patrol_left"] = map_object.properties.get("patrol_left")
            extra["patrol_right"] = map_object.properties.get("patrol_right")
        elif enemy_type is AngryPig:
            extra["patrol_left"] = float(map_object.properties.get("patrol_left", 0))
            extra["patrol_right"] = float(map_object.properties.get("patrol_right", self.width))

        enemy = enemy_type(
            position,
            None,
            left_wall=0,
            right_wall=self.width,
            sprite_manager=self.sprite_manager,
            platforms=self.build_terrain_platforms(),
            **extra,
        )
        self.enemies.append(enemy)
        self.add_object(enemy)

    def build_terrain_platforms(self):
        platforms = [terrain.get_collision_rect() for terrain in self.terrain]
        for platform in [*self.fans, *self.trampolines, *self.falling_platforms]:
            platform_rect = platform.get_collision_rect()
            if platform_rect is not None:
                platforms.append(platform_rect)
        return platforms

    def refresh_terrain_collision(self):
        platforms = self.build_terrain_platforms()
        for entity in [self.ball, *self.enemies]:
            if entity.active:
                entity.terrain.platforms = platforms

    def handle_event(self, event):
        if self.game_complete:
            restart_key = event.type == pygame.KEYDOWN and event.key == pygame.K_r
            restart_click = (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.restart_button_rect.collidepoint(event.pos)
            )
            if restart_key or restart_click:
                self.restart_game()
            return

        for obj in self.objects:
            if obj.active:
                obj.handle_event(event)

    def update(self, dt):
        if self.game_complete:
            return

        keys = pygame.key.get_pressed()
        if self.ball.active:
            self.ball.handle_input(keys)

        for enemy in self.enemies:
            if enemy.active:
                enemy.update_ai(self.ball, dt)
                if hasattr(enemy, "drain_projectiles"):
                    for projectile in enemy.drain_projectiles():
                        self.enemy_projectiles.append(projectile)
                        self.hazards.append(projectile)
                        self.add_object(projectile)

        self.refresh_terrain_collision()
        for obj in self.objects:
            if obj.active:
                obj.physics(dt)

        if self.ball.active:
            self.handle_player_mask_contacts()

        EntityCollision.resolve(self.objects)

        self.handle_checkpoint_contacts()
        self.handle_orange_contacts()
        self.handle_finish_contacts()

        if self.ball.active:
            for fan in self.fans:
                fan.apply_effect(self.ball)
            for trampoline in self.trampolines:
                trampoline.apply_effect(self.ball)
            for falling_platform in self.falling_platforms:
                falling_platform.apply_effects(self.ball)
                platform_rect = falling_platform.get_collision_rect()
                if platform_rect is not None and falling_platform.is_player_underneath(self.ball):
                    self.ball.take_damage(1)

        for obj in self.objects:
            if not obj.active:
                continue
            if obj in self.falling_platforms:
                obj.update(dt, screen_height=self.height)
            else:
                obj.update(dt)

        if self.ball.health <= 0 or self.ball.position.y > self.height + self.tile_size * 2:
            self.respawn_player()
        self.background_scroll_y = (
            self.background_scroll_y + self.background_scroll_speed * dt
        ) % self.background_tile.get_height()
        self.update_camera(dt)

    def handle_player_mask_contacts(self):
        for obj in [*self.hazards, *self.enemies]:
            if not obj.active or not MaskCollision.overlaps(self.ball, obj):
                continue

            if obj in self.enemies and self.is_stomping_enemy(obj):
                self.ball.velocity.y = -self.ball.jump_speed * 0.55
                self.ball.on_ground = False
                self.ball.jump_count = 1
                continue

            knockback = self.get_contact_direction(self.ball, obj)
            self.ball.take_damage(
                getattr(obj, "contact_damage", 1),
                knockback=knockback,
                knockback_distance=self.tile_size * getattr(obj, "contact_knockback_blocks", 2),
                knockback_duration=getattr(obj, "contact_knockback_duration", 0.25),
                knockback_up_distance=self.tile_size * getattr(obj, "contact_knockback_up_blocks", 0.9),
            )
            if obj in self.enemies and hasattr(obj, "on_hit_player"):
                obj.on_hit_player()
            if getattr(obj, "destroy_on_contact", False):
                obj.active = False

    def is_stomping_enemy(self, enemy):
        if self.ball.velocity.y <= 0:
            return False
        player_rect = pygame.Rect(self.ball.get_collision_rect())
        enemy_rect = pygame.Rect(enemy.get_collision_rect())
        player_above_center = self.ball.position.y < enemy_rect.centery
        feet_inside_head_zone = player_rect.bottom <= enemy_rect.top + enemy_rect.height * 0.55
        horizontal_overlap = player_rect.right > enemy_rect.left and player_rect.left < enemy_rect.right
        return player_above_center and feet_inside_head_zone and horizontal_overlap

    @staticmethod
    def get_contact_direction(target, source):
        source_rect = source.get_collision_rect()
        if source_rect is None:
            offset = target.position - source.position
        else:
            source_center = pygame.Vector2(
                source_rect[0] + source_rect[2] / 2,
                source_rect[1] + source_rect[3] / 2,
            )
            offset = target.position - source_center
        return pygame.Vector2(1.0, -1.0) if offset.length_squared() == 0 else offset.normalize()

    def respawn_player(self):
        self.ball.position.update(self.spawn_position)
        self.ball.velocity.update(0, 0)
        self.ball.health = self.ball.max_health
        self.ball.damage_timer = 0.8
        self.ball.jump_count = 0
        self.ball.used_double_jump = False
        self._reset_enemies()
        self._reset_falling_platforms()

    def _reset_enemies(self):
        old_enemies = set(self.enemies)
        old_projectiles = set(self.enemy_projectiles)
        self.objects = [obj for obj in self.objects if obj not in old_enemies and obj not in old_projectiles]
        self.hazards = [hazard for hazard in self.hazards if hazard not in old_projectiles]
        self.enemies = []
        self.enemy_projectiles = []
        for map_object in self.map.objects:
            enemy_type = self.ENEMY_TYPES.get(map_object.type)
            if enemy_type is not None:
                self._spawn_enemy(enemy_type, map_object)

    def _reset_falling_platforms(self):
        for platform in self.falling_platforms:
            platform.position.update(platform.initial_position)
            platform.falling = False
            platform.hidden = False
            platform.respawn_timer = 0.0
            platform.animation.set_state("idle")

    def handle_checkpoint_contacts(self):
        for checkpoint in self.checkpoints:
            if checkpoint.activated or not checkpoint.overlaps(self.ball):
                continue
            checkpoint.activated = True
            self.spawn_position.update(checkpoint.respawn_position)
            self.background_tile = self.background_tiles["blue"]

    def handle_finish_contacts(self):
        if any(marker.overlaps(self.ball) for marker in self.finish_markers):
            self.ball.velocity.update(0, 0)
            self.game_complete = True

    def handle_orange_contacts(self):
        for orange in self.oranges:
            if orange.active and orange.collect(self.ball):
                self.score += 1

    def restart_game(self):
        self.game_complete = False
        self.background_tile = self.background_tiles["brown"]
        self.spawn_position.update(self.initial_spawn_position)
        self.score = 0
        for orange in self.oranges:
            orange.reset()
        for checkpoint in self.checkpoints:
            checkpoint.activated = False
        self.respawn_player()
        self.camera.update(0, 0)

    def update_camera(self, dt):
        target_x = self.ball.position.x - self.screen_width / 2
        target_x = max(0, min(target_x, self.width - self.screen_width))
        follow = 1 - math.exp(-5.5 * dt)
        self.camera.x += (target_x - self.camera.x) * follow

    def render_background(self):
        tile_width, tile_height = self.background_tile.get_size()
        start_y = int(self.background_scroll_y) - tile_height
        for y in range(start_y, self.height + tile_height, tile_height):
            for x in range(0, self.width, tile_width):
                self.world_surface.blit(self.background_tile, (x, y))

    def render(self, screen):
        if self.game_complete:
            self.render_end_screen(screen)
            return

        self.render_background()
        for obj in self.objects:
            if obj.active:
                obj.render(self.world_surface)
        screen.blit(self.world_surface, (-int(self.camera.x), 0))

        heart_gap = 6
        heart_x = self.BUTTON_MARGIN
        for index in range(self.ball.health):
            screen.blit(
                self.heart_image,
                (heart_x + index * (self.heart_image.get_width() + heart_gap), self.BUTTON_MARGIN),
            )
        self.render_score(screen)

    def render_score(self, screen):
        gap = 8
        count_image = self.get_score_image()
        total_width = self.score_orange_image.get_width() + gap + count_image.get_width()
        x = self.screen_width - self.BUTTON_MARGIN - total_width
        y = self.BUTTON_MARGIN
        screen.blit(self.score_orange_image, (x, y - 14))
        screen.blit(count_image, (x + self.score_orange_image.get_width() + gap, y))

    def get_score_image(self):
        if self.score > 0:
            number = min(self.score, 50)
            if number not in self.score_image_cache:
                path = WorldProps.LEVEL_NUMBERS / f"{number:02}.png"
                self.score_image_cache[number] = pygame.transform.scale_by(
                    pygame.image.load(path).convert_alpha(),
                    2,
                )
            return self.score_image_cache[number]

        source = pygame.Rect(0, 30, 8, 10)
        return pygame.transform.scale(self.text_sprite_sheet.subsurface(source), (24, 30))

    def render_end_screen(self, screen):
        tile_width, tile_height = self.background_tiles["blue"].get_size()
        for y in range(0, self.height, tile_height):
            for x in range(0, self.screen_width, tile_width):
                screen.blit(self.background_tiles["blue"], (x, y))

        trophy_rect = self.end_trophy_image.get_rect(center=(self.screen_width // 2, 205))
        screen.blit(self.end_trophy_image, trophy_rect)
        self.render_bitmap_text(screen, "THE END", (self.screen_width // 2, 365), scale=5)
        screen.blit(self.restart_button, self.restart_button_rect)

    def render_bitmap_text(self, screen, text, center, scale=4):
        glyph_width = 8 * scale
        glyph_height = 10 * scale
        spacing = 2 * scale
        text_width = sum(glyph_width if char != " " else glyph_width // 2 for char in text)
        text_width += max(0, len(text) - 1) * spacing
        x = center[0] - text_width / 2
        y = center[1] - glyph_height / 2
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for char in text:
            if char == " ":
                x += glyph_width / 2 + spacing
                continue
            index = alphabet.index(char)
            source = pygame.Rect((index % 10) * 8, (index // 10) * 10, 8, 10)
            glyph = pygame.transform.scale(
                self.text_sprite_sheet.subsurface(source),
                (glyph_width, glyph_height),
            )
            screen.blit(glyph, (int(x), int(y)))
            x += glyph_width + spacing
from objects.Checkpoint import Checkpoint
