from pathlib import Path

ASSETS = Path("_assets")
SOUNDTRACK = Path("_soundtrack")

class Sprites:
    """ENEMIES"""

    """TRAPS"""
    SAW         = ASSETS / "Traps/Saw/on.png"
    SAW_OFF     = ASSETS / "Traps/Saw/off.png"
    SAW_ON      = ASSETS / "Traps/Saw/on.png"
    SAW_CHAIN   = ASSETS / "Traps/Saw/Chain.png"
    FAN         = ASSETS / "Traps/Fan/On (24x8).png"
    TRAMPOLINE_IDLE = ASSETS / "Traps/Trampoline/Idle.png"
    TRAMPOLINE_JUMP = ASSETS / "Traps/Trampoline/Jump (28x28).png"
    FALLING_PLATFORM_OFF = ASSETS / "Traps/Falling Platforms/Off.png"
    FALLING_PLATFORM_ON  = ASSETS / "Traps/Falling Platforms/On (32x10).png"
    SPIKES      = ASSETS / "Traps/Spikes/Idle.png"
    PLATFORM    = ASSETS / "sprites/platform.png"


class MenuButtons:
    NEXT = ASSETS / "Menu/Buttons/Next.png"
    RESTART = ASSETS / "Menu/Buttons/Restart.png"


class WorldProps:
    BOX_1 = ASSETS / "Items/Boxes/Box1/Idle.png"
    BOX_2 = ASSETS / "Items/Boxes/Box2/Idle.png"
    BOX_3 = ASSETS / "Items/Boxes/Box3/Idle.png"
    START = ASSETS / "Items/Checkpoints/Start/Start (Idle).png"
    CHECKPOINT = ASSETS / "Items/Checkpoints/Checkpoint/Checkpoint (Flag Out) (64x64).png"
    END = ASSETS / "Items/Checkpoints/End/End (Idle).png"
    FINISH = ASSETS / "Items/Checkpoints/Checkpoint/Checkpoint (Flag Idle)(64x64).png"
    HEART = ASSETS / "Hearts/heart_32x32.png"
    TEXT_WHITE = ASSETS / "Menu/Text/Text (White) (8x10).png"
    ORANGE = ASSETS / "Items/Fruits/Orange.png"
    FRUIT_COLLECTED = ASSETS / "Items/Fruits/Collected.png"
    LEVEL_NUMBERS = ASSETS / "Menu/Levels"


class Backgrounds:
    BLUE = ASSETS / "Background/Blue.png"
    BROWN = ASSETS / "Background/Brown.png"
    GRAY = ASSETS / "Background/Gray.png"
    GREEN = ASSETS / "Background/Green.png"
    PINK = ASSETS / "Background/Pink.png"

from dataclasses import dataclass

class Skins:
    NINJA_FROG    = ASSETS / "MainCharacters/NinjaFrog"

class PlayerAnimations:
    NINJA_FROG_IDLE        = ASSETS / "MainCharacters/NinjaFrog/idle.png"
    NINJA_FROG_RUN         = ASSETS / "MainCharacters/NinjaFrog/run.png"
    NINJA_FROG_JUMP        = ASSETS / "MainCharacters/NinjaFrog/jump.png"
    NINJA_FROG_DOUBLE_JUMP = ASSETS / "MainCharacters/NinjaFrog/double_jump.png"
    NINJA_FROG_WALL_JUMP   = ASSETS / "MainCharacters/NinjaFrog/wall_jump.png"
    NINJA_FROG_HIT         = ASSETS / "MainCharacters/NinjaFrog/hit.png"

class ChickenAnimations:
    IDLE = ASSETS / "Enemies/Chicken/Idle (32x34).png"
    RUN  = ASSETS / "Enemies/Chicken/Run (32x34).png"
    HIT  = ASSETS / "Enemies/Chicken/Hit (32x34).png"

class AngryPigAnimations:
    IDLE  = ASSETS / "Enemies/AngryPig/Idle (36x30).png"
    WALK  = ASSETS / "Enemies/AngryPig/Walk (36x30).png"
    RUN   = ASSETS / "Enemies/AngryPig/Run (36x30).png"
    HIT_1 = ASSETS / "Enemies/AngryPig/Hit 1 (36x30).png"
    HIT_2 = ASSETS / "Enemies/AngryPig/Hit 2 (36x30).png"

class BunnyAnimations:
    IDLE = ASSETS / "Enemies/Bunny/Idle (34x44).png"
    RUN  = ASSETS / "Enemies/Bunny/Run (34x44).png"
    JUMP = ASSETS / "Enemies/Bunny/Jump.png"
    FALL = ASSETS / "Enemies/Bunny/Fall.png"
    HIT  = ASSETS / "Enemies/Bunny/Hit (34x44).png"

class GhostAnimations:
    APPEAR     = ASSETS / "Enemies/Ghost/Appear (44x30).png"
    DISAPPEAR  = ASSETS / "Enemies/Ghost/Desappear (44x30).png"
    IDLE       = ASSETS / "Enemies/Ghost/Idle (44x30).png"
    HIT        = ASSETS / "Enemies/Ghost/Hit (44x30).png"

class SlimeAnimations:
    IDLE_RUN = ASSETS / "Enemies/Slime/Idle-Run (44x30).png"
    HIT      = ASSETS / "Enemies/Slime/Hit (44x30).png"

class RadishAnimations:
    IDLE_1 = ASSETS / "Enemies/Radish/Idle 1 (30x38).png"
    IDLE_2 = ASSETS / "Enemies/Radish/Idle 2 (30x38).png"
    RUN    = ASSETS / "Enemies/Radish/Run (30x38).png"
    HIT    = ASSETS / "Enemies/Radish/Hit (30x38).png"

class DuckAnimations:
    IDLE               = ASSETS / "Enemies/Duck/Idle (36x36).png"
    JUMP_ANTICIPATION  = ASSETS / "Enemies/Duck/Jump Anticipation (36x36).png"
    JUMP               = ASSETS / "Enemies/Duck/Jump (36x36).png"
    FALL               = ASSETS / "Enemies/Duck/Fall (36x36).png"
    HIT                = ASSETS / "Enemies/Duck/Hit (36x36).png"

@dataclass
class SkinData:
    x: int
    y: int
    width: int
    height: int
    solid: bool    = True
    slidable: bool = False
    deadly: bool   = False

@dataclass
class TileData:
    id: str
    x: int
    y: int
    width: int
    height: int
    solid: bool    = True
    slidable: bool = False
    deadly: bool   = False

class Tiles:
    FILE = ASSETS / "Terrain/Terrain.png"

    WOOD          = TileData("wood",         x=0,  y=64,   width=48, height=48)
    BAMBU          = TileData("bambu",       x=0,  y=128,   width=48, height=48)

    STONE         = TileData("stone",        x=2,   y=2,   width=48, height=48)
    BRICK         = TileData("brick",        x=272,  y=64,   width=48, height=48)

    GRASS         = TileData("grass",         x=96,  y=0,   width=48, height=48)
    ORANGE_GRASS  = TileData("orange_grass",  x=96,  y=64,   width=48, height=48)
    PINK_GRASS    = TileData("pink_grass",    x=96,  y=128,   width=48, height=48)


    SPIKE_ORANGE  = TileData("spike_orange",  x=138, y=70,  width=64, height=64, deadly=True)
    STICK         = TileData("stick",         x=420, y=2,   width=96, height=16)
    ICE           = TileData("ice",           x=2,   y=210, width=64, height=64, slidable=True)

class Audio:
    FOOTSTEP    = ASSETS / "audio/footstep.wav"
    JUMP_2      = ASSETS / "audio/jump2.wav"
    DAMAGE      = ASSETS / "audio/damage.wav"

    @staticmethod
    def soundtrack_files():
        extensions = {".wav", ".mp3", ".ogg"}
        return sorted(path for path in SOUNDTRACK.iterdir() if path.is_file() and path.suffix.lower() in extensions)
