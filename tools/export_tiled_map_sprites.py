"""Create static, 2x sprites and a tiled Brown background for the Tiled map."""

from pathlib import Path

import pygame

from constants.paths import (
    AngryPigAnimations,
    Backgrounds,
    BunnyAnimations,
    ChickenAnimations,
    DuckAnimations,
    GhostAnimations,
    PlayerAnimations,
    RadishAnimations,
    SlimeAnimations,
    Sprites,
)


OUTPUT_DIRECTORY = Path("generated/map_sprites")
MAP_SIZE = (1920, 720)


def export_frame(name, path, frame_size):
    sheet = pygame.image.load(path).convert_alpha()
    frame = sheet.subsurface(pygame.Rect(0, 0, *frame_size)).copy()
    pygame.image.save(pygame.transform.scale2x(frame), OUTPUT_DIRECTORY / f"{name}.png")


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    for name, path, size in (
        ("player", PlayerAnimations.NINJA_FROG_IDLE, (32, 32)),
        ("chicken", ChickenAnimations.IDLE, (32, 34)),
        ("angry_pig", AngryPigAnimations.IDLE, (36, 30)),
        ("bunny", BunnyAnimations.IDLE, (34, 44)),
        ("ghost", GhostAnimations.IDLE, (44, 30)),
        ("slime", SlimeAnimations.IDLE_RUN, (44, 30)),
        ("radish", RadishAnimations.IDLE_1, (30, 38)),
        ("duck", DuckAnimations.IDLE, (36, 36)),
        ("spikes", Sprites.SPIKES, (16, 16)),
        ("saw", Sprites.SAW_OFF, (38, 38)),
        ("fan", Sprites.FAN, (24, 8)),
        ("trampoline", Sprites.TRAMPOLINE_IDLE, (28, 28)),
        ("falling_platform", Sprites.FALLING_PLATFORM_OFF, (32, 10)),
    ):
        export_frame(name, path, size)

    # PendulumSaw uses the same saw head in the game; its chain is represented
    # by custom object properties in the TMX.
    pygame.image.save(pygame.image.load(OUTPUT_DIRECTORY / "saw.png"), OUTPUT_DIRECTORY / "pendulum_saw.png")

    brown_tile = pygame.image.load(Backgrounds.BROWN).convert()
    background = pygame.Surface(MAP_SIZE)
    for y in range(0, MAP_SIZE[1], brown_tile.get_height()):
        for x in range(0, MAP_SIZE[0], brown_tile.get_width()):
            background.blit(brown_tile, (x, y))
    pygame.image.save(background, OUTPUT_DIRECTORY / "brown_background.png")
    pygame.quit()


if __name__ == "__main__":
    main()
