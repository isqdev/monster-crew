from constants.paths import DuckAnimations
from core.Animation import AnimationConfig


DUCK_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle": AnimationConfig(
        path=DuckAnimations.IDLE,
        frame_width=36,
        frame_height=36,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "anticipation": AnimationConfig(
        path=DuckAnimations.JUMP_ANTICIPATION,
        frame_width=36,
        frame_height=36,
        frame_count=None,
        speed=0.06,
        loop=False,
    ),
    "jump": AnimationConfig(
        path=DuckAnimations.JUMP,
        frame_width=36,
        frame_height=36,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
    "fall": AnimationConfig(
        path=DuckAnimations.FALL,
        frame_width=36,
        frame_height=36,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
    "hit": AnimationConfig(
        path=DuckAnimations.HIT,
        frame_width=36,
        frame_height=36,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
