"""Export the terrain rectangles declared in constants.paths.Tiles as PNG files."""

from pathlib import Path

import pygame

from constants.paths import Tiles


OUTPUT_DIRECTORY = Path("generated/terrain_tiles")


def mapped_tiles():
    for name in dir(Tiles):
        value = getattr(Tiles, name)
        if hasattr(value, "id") and hasattr(value, "x") and hasattr(value, "width"):
            yield name.lower(), value


def main():
    pygame.init()
    source_path = Path(Tiles.FILE)
    terrain = pygame.image.load(source_path)
    source_bounds = terrain.get_rect()
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    exported = []
    skipped = []
    for name, tile in mapped_tiles():
        source = pygame.Rect(tile.x, tile.y, tile.width, tile.height)
        if not source_bounds.contains(source):
            skipped.append((name, source))
            continue

        pygame.image.save(terrain.subsurface(source).copy(), OUTPUT_DIRECTORY / f"{name}.png")
        exported.append(name)

    print(f"Exported {len(exported)} tile sprites to {OUTPUT_DIRECTORY}")
    for name, source in skipped:
        print(f"Skipped {name}: mapped rectangle {tuple(source)} is outside {source_path}")
    pygame.quit()


if __name__ == "__main__":
    main()
