from constants.paths import SlimeAnimations
from core.Animation import AnimationConfig


SLIME_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle": AnimationConfig(
        path=SlimeAnimations.IDLE_RUN,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.14,
        loop=True,
    ),
    "run": AnimationConfig(
        path=SlimeAnimations.IDLE_RUN,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.09,
        loop=True,
    ),
    "hit": AnimationConfig(
        path=SlimeAnimations.HIT,
        frame_width=44,
        frame_height=30,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
