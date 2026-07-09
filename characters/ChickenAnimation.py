from constants.paths import ChickenAnimations
from core.Animation import AnimationConfig


CHICKEN_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle": AnimationConfig(
        path=ChickenAnimations.IDLE,
        frame_width=32,
        frame_height=34,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "run": AnimationConfig(
        path=ChickenAnimations.RUN,
        frame_width=32,
        frame_height=34,
        frame_count=None,
        speed=0.08,
        loop=True,
    ),
    "hit": AnimationConfig(
        path=ChickenAnimations.HIT,
        frame_width=32,
        frame_height=34,
        frame_count=None,
        speed=0.1,
        loop=False,
    ),
}
