import pygame

from characters.Character import Character


class Enemy(Character):
    def __init__(self, position, collider_size, floor_y, gravity=1400, move_speed=200, color=(50, 50, 50), left_wall=0, right_wall=None, sprite_manager=None, animations=None, platforms=None):
        super().__init__(position, collider_size, floor_y, gravity=gravity, move_speed=move_speed, color=color, left_wall=left_wall, right_wall=right_wall, sprite_manager=sprite_manager, animations=animations, platforms=platforms)

    def update_ai(self, player, dt):
        pass

