from constants.paths import RadishAnimations
from core.Animation import AnimationConfig


RADISH_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle_1": AnimationConfig(
        path=RadishAnimations.IDLE_1,
        frame_width=30,
        frame_height=38,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "idle_2": AnimationConfig(
        path=RadishAnimations.IDLE_2,
        frame_width=30,
        frame_height=38,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "run": AnimationConfig(
        path=RadishAnimations.RUN,
        frame_width=30,
        frame_height=38,
        frame_count=None,
        speed=0.08,
        loop=True,
    ),
    "hit": AnimationConfig(
        path=RadishAnimations.HIT,
        frame_width=30,
        frame_height=38,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
