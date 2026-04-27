"""Game-wide constants — import this module everywhere instead of hard-coding values."""

SCREEN_WIDTH  = 1000
SCREEN_HEIGHT = 600
FPS           = 60
TITLE         = "Platformer Adventure"

# ── Colours (R, G, B) ─────────────────────────────────────────────────────────
WHITE      = (255, 255, 255)
BLACK      = (  0,   0,   0)
RED        = (220,  50,  50)
DARK_RED   = (160,  20,  20)
GREEN      = ( 50, 180,  50)
BLUE       = ( 50, 100, 220)
YELLOW     = (255, 215,   0)
GRAY       = (150, 150, 150)
DARK_GRAY  = ( 80,  80,  80)
LIGHT_GRAY = (200, 200, 200)
SKY_BLUE   = (135, 206, 235)
BROWN      = (139,  90,  43)
DARK_BROWN = (100,  60,  20)
ORANGE      = (255, 140,   0)
PURPLE      = (140,   0, 220)
DARK_PURPLE = ( 70,   0, 110)
LAVA_RED    = (200,  20,   0)
LAVA_ORANGE = (255,  90,   0)
LAVA_YELLOW = (255, 200,   0)
DARK_GREEN   = ( 25, 120,  25)
STONE_GRAY   = (135, 125, 115)
STONE_DARK   = ( 85,  75,  65)
CHIMP_DARK   = ( 28,  16,   6)
CHIMP_MED    = ( 82,  45,  16)
CHIMP_FACE   = (172, 112,  62)
STEEL_GRAY   = (112, 108, 138)
STEEL_DARK   = ( 66,  62,  92)
STEEL_LIGHT  = (158, 154, 184)
RIVET_GOLD   = (160, 138,  72)

# ── Player physics ────────────────────────────────────────────────────────────
PLAYER_SPEED         = 5
JUMP_FORCE           = -15
GRAVITY              = 0.75
MAX_FALL_VEL         = 18
PLAYER_W             = 36
PLAYER_H             = 48
STARTING_LIVES       = 3
INVINCIBILITY_FRAMES = 90   # 1.5 s at 60 fps

# ── Enemy ─────────────────────────────────────────────────────────────────────
ENEMY_SPEED = 1.4   # 30 % slower than original 2.0
ENEMY_W     = 36
ENEMY_H     = 36

# ── Scoring ───────────────────────────────────────────────────────────────────
COIN_VALUE  = 10
STOMP_BONUS = 20

# ── Game states ───────────────────────────────────────────────────────────────
STATE_MENU         = "menu"
STATE_LEVEL_SELECT = "level_select"
STATE_PLAYING      = "playing"
STATE_GAME_OVER    = "game_over"
STATE_WIN          = "win"
STATE_LEADERBOARD  = "leaderboard"
