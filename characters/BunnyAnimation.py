from constants.paths import BunnyAnimations
from core.Animation import AnimationConfig


BUNNY_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle": AnimationConfig(
        path=BunnyAnimations.IDLE,
        frame_width=34,
        frame_height=44,
        frame_count=None,
        speed=0.12,
        loop=True,
    ),
    "run": AnimationConfig(
        path=BunnyAnimations.RUN,
        frame_width=34,
        frame_height=44,
        frame_count=None,
        speed=0.08,
        loop=True,
    ),
    "jump": AnimationConfig(
        path=BunnyAnimations.JUMP,
        frame_width=34,
        frame_height=44,
        frame_count=None,
        speed=0.1,
        loop=False,
    ),
    "fall": AnimationConfig(
        path=BunnyAnimations.FALL,
        frame_width=34,
        frame_height=44,
        frame_count=None,
        speed=0.1,
        loop=False,
    ),
    "hit": AnimationConfig(
        path=BunnyAnimations.HIT,
        frame_width=34,
        frame_height=44,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
