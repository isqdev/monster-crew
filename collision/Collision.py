import pygame


class TerrainCollision:
    def __init__(self, floor_y, left_wall=0, right_wall=None, platforms=None):
        self.floor_y = floor_y
        self.left_wall = left_wall
        self.right_wall = right_wall
        self.platforms = platforms or []

    def resolve(self, obj):
        on_surface = False
        obj.on_ground = False

        for platform in self.platforms:
            if EntityCollision.resolve_rect_static(obj, platform):
                on_surface = obj.on_ground or on_surface

        left, top, width, height = obj.get_collision_rect()
        right = left + width
        bottom = top + height

        if self.floor_y is not None and not on_surface and bottom >= self.floor_y:
            obj.position.y -= bottom - self.floor_y
            obj.velocity.y = 0
            on_surface = True

        obj.on_ground = on_surface

        left, top, width, height = obj.get_collision_rect()
        right = left + width

        if left <= self.left_wall:
            obj.position.x += self.left_wall - left
            obj.velocity.x = 0

        if self.right_wall is not None and right >= self.right_wall:
            obj.position.x -= right - self.right_wall
            obj.velocity.x = 0


class EntityCollision:
    @staticmethod
    def resolve(objects):
        active_solids = [
            obj
            for obj in objects
            if getattr(obj, "active", False)
            and getattr(obj, "collision_enabled", False)
            and getattr(obj, "solid", False)
            and obj.get_collision_rect() is not None
        ]

        for index, first in enumerate(active_solids):
            for second in active_solids[index + 1:]:
                EntityCollision.resolve_pair(first, second)

    @staticmethod
    def resolve_pair(first, second):
        return EntityCollision.resolve_rect_rect(first, second)

    @staticmethod
    def resolve_rect_static(obj, static_rect):
        collision = EntityCollision.get_rect_collision(obj.get_collision_rect(), static_rect)
        if collision is None:
            return False

        normal, penetration = collision
        EntityCollision.separate(obj, None, normal, penetration)
        if normal.y < 0:
            obj.on_ground = True
        return True

    @staticmethod
    def resolve_rect_rect(first, second):
        collision = EntityCollision.get_rect_collision(first.get_collision_rect(), second.get_collision_rect())
        if collision is None:
            return False

        normal, penetration = collision
        EntityCollision.separate(first, second, normal, penetration)

        if normal.y < 0:
            first.on_ground = True
        elif normal.y > 0:
            second.on_ground = True

        return True

    @staticmethod
    def get_rect_collision(first_rect, second_rect):
        first_center, first_half = EntityCollision.get_rect_center_and_half_size(first_rect)
        second_center, second_half = EntityCollision.get_rect_center_and_half_size(second_rect)

        offset = first_center - second_center
        overlap_x = first_half.x + second_half.x - abs(offset.x)
        overlap_y = first_half.y + second_half.y - abs(offset.y)

        if overlap_x <= 0 or overlap_y <= 0:
            return None

        if overlap_x < overlap_y:
            normal = pygame.Vector2(1 if offset.x >= 0 else -1, 0)
            return normal, overlap_x

        normal = pygame.Vector2(0, 1 if offset.y >= 0 else -1)
        return normal, overlap_y

    @staticmethod
    def get_rect_center_and_half_size(rect):
        position = pygame.Vector2(rect[0], rect[1])
        size = pygame.Vector2(rect[2], rect[3])
        return position + size / 2, size / 2

    @staticmethod
    def separate(first, second, normal, penetration):
        first_movable = EntityCollision.is_movable(first)
        second_movable = EntityCollision.is_movable(second)

        if first_movable and second_movable:
            first.position += normal * (penetration / 2)
            second.position -= normal * (penetration / 2)
            EntityCollision.stop_velocity_towards(first, -normal)
            EntityCollision.stop_velocity_towards(second, normal)
        elif first_movable:
            first.position += normal * penetration
            EntityCollision.stop_velocity_towards(first, -normal)
        elif second_movable:
            second.position -= normal * penetration
            EntityCollision.stop_velocity_towards(second, normal)

    @staticmethod
    def is_movable(obj):
        return obj is not None and getattr(obj, "collision_mass", 0) > 0

    @staticmethod
    def stop_velocity_towards(obj, normal):
        if obj is None or not hasattr(obj, "velocity"):
            return
        velocity_towards_normal = obj.velocity.dot(normal)
        if velocity_towards_normal > 0:
            obj.velocity -= normal * velocity_towards_normal


class MaskCollision:
    @staticmethod
    def overlaps(first, second):
        if not getattr(first, "mask_collision_enabled", False):
            return False
        if not getattr(second, "mask_collision_enabled", False):
            return False

        first_mask = first.get_mask()
        second_mask = second.get_mask()
        if first_mask is None or second_mask is None:
            return False

        first_position = first.get_mask_position()
        second_position = second.get_mask_position()
        offset = second_position - first_position
        return first_mask.overlap(second_mask, (int(offset.x), int(offset.y))) is not None
