import pygame


class SpriteManager:
    def __init__(self):
        self.cache: dict[tuple[object, int, int, int | None], list[pygame.Surface]] = {}

    def get_sheet(self, path, frame_width: int, frame_height: int, frame_count: int | None = None) -> list[pygame.Surface]:
        key = (path, frame_width, frame_height, frame_count)
        if key in self.cache:
            return self.cache[key]

        sheet = pygame.image.load(path).convert_alpha()
        sheet_width, sheet_height = sheet.get_size()
        columns = sheet_width // frame_width
        rows = sheet_height // frame_height
        max_frames = max(0, columns * rows)
        total = frame_count if frame_count is not None else max_frames

        frames: list[pygame.Surface] = []
        for index in range(min(total, max_frames)):
            x = (index % columns) * frame_width
            y = (index // columns) * frame_height
            rect = pygame.Rect(x, y, frame_width, frame_height)
            frames.append(sheet.subsurface(rect).copy())

        self.cache[key] = frames
        return frames

