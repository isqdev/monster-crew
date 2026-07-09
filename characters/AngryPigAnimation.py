from constants.paths import AngryPigAnimations
from core.Animation import AnimationConfig


ANGRY_PIG_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle": AnimationConfig(
        path=AngryPigAnimations.IDLE,
        frame_width=36,
        frame_height=30,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "walk": AnimationConfig(
        path=AngryPigAnimations.WALK,
        frame_width=36,
        frame_height=30,
        frame_count=None,
        speed=0.1,
        loop=True,
    ),
    "run": AnimationConfig(
        path=AngryPigAnimations.RUN,
        frame_width=36,
        frame_height=30,
        frame_count=None,
        speed=0.07,
        loop=True,
    ),
    "hit_1": AnimationConfig(
        path=AngryPigAnimations.HIT_1,
        frame_width=36,
        frame_height=30,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
    "hit_2": AnimationConfig(
        path=AngryPigAnimations.HIT_2,
        frame_width=36,
        frame_height=30,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
