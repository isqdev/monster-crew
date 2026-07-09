from constants.paths import PlayerAnimations
from core.Animation import AnimationConfig


PLAYER_ANIMATIONS: dict[str, AnimationConfig] = {
    "idle": AnimationConfig(
        path=PlayerAnimations.NINJA_FROG_IDLE,
        frame_width=32,
        frame_height=32,
        frame_count=None,
        speed=0.1,
        loop=True,
    ),
    "run": AnimationConfig(
        path=PlayerAnimations.NINJA_FROG_RUN,
        frame_width=32,
        frame_height=32,
        frame_count=None,
        speed=0.08,
        loop=True,
    ),
    "jump": AnimationConfig(
        path=PlayerAnimations.NINJA_FROG_JUMP,
        frame_width=32,
        frame_height=32,
        frame_count=None,
        speed=0.1,
        loop=False,
    ),
    "double_jump": AnimationConfig(
        path=PlayerAnimations.NINJA_FROG_DOUBLE_JUMP,
        frame_width=32,
        frame_height=32,
        frame_count=None,
        speed=0.1,
        loop=False,
    ),
    "wall_jump": AnimationConfig(
        path=PlayerAnimations.NINJA_FROG_WALL_JUMP,
        frame_width=32,
        frame_height=32,
        frame_count=None,
        speed=0.1,
        loop=False,
    ),
    "hit": AnimationConfig(
        path=PlayerAnimations.NINJA_FROG_HIT,
        frame_width=32,
        frame_height=32,
        frame_count=None,
        speed=0.08,
        loop=False,
    ),
}
