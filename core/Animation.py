from dataclasses import dataclass
from pathlib import Path
import pygame


@dataclass(frozen=True)
class AnimationConfig:
    path: Path
    frame_width: int
    frame_height: int
    frame_count: int | None
    speed: float
    loop: bool


class AnimationController:
    def __init__(self):
        self.states: dict[str, dict[str, object]] = {}
        self.state: str | None = None
        self.frame_index = 0
        self.last_update = pygame.time.get_ticks()

    def add_state(self, name: str, frames: list[pygame.Surface], speed: float, loop: bool):
        self.states[name] = {"frames": frames, "speed": speed, "loop": loop}
        if self.state is None:
            self.set_state(name)

    def set_state(self, name: str, force: bool = False):
        if name not in self.states:
            return
        if force or self.state != name:
            self.state = name
            self.frame_index = 0
            self.last_update = pygame.time.get_ticks()

    def update(self) -> pygame.Surface | None:
        if self.state is None:
            return None

        data = self.states[self.state]
        frames = data["frames"]
        if not frames:
            return None

        frame_ms = max(1, int(data["speed"] * 1000))
        now = pygame.time.get_ticks()
        if now - self.last_update >= frame_ms:
            self.last_update = now
            self.frame_index += 1
            if self.frame_index >= len(frames):
                if data["loop"]:
                    self.frame_index = 0
                else:
                    self.frame_index = len(frames) - 1

        return frames[self.frame_index]

