from constants.paths import GhostAnimations
from core.Animation import AnimationConfig


GHOST_ANIMATIONS: dict[str, AnimationConfig] = {
    "appear": AnimationConfig(
        path=GhostAnimations.APPEAR,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.06,
        loop=False,
    ),
    "idle": AnimationConfig(
        path=GhostAnimations.IDLE,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "disappear": AnimationConfig(
        path=GhostAnimations.DISAPPEAR,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.06,
        loop=False,
    ),
    "hit": AnimationConfig(
        path=GhostAnimations.HIT,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
