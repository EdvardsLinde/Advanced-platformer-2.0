"""
Level data.  Each level is a plain dict — no imports required.

Keys
----
start     : (x, y)                      player spawn position
platforms : list of (x, y, width, height)
coins     : list of (x, y)
enemies   : list of (x, y, patrol_left, patrol_right)
flag      : (x, y)                      level-exit position
"""

# Enemy y = platform_top_y - ENEMY_H (36), so they sit exactly on top.
# Coin  y = platform_top_y - 22        so they float just above the surface.

LEVEL_1 = {
    "start": (60, 480),
    "platforms": [
        # ── Ground ──────────────────────────────────────────────
        (0,   560, 1000, 40),
        # ── Floating platforms (left to right, bottom to top) ───
        (200, 460,  150, 20),
        (100, 360,  120, 20),
        (420, 390,  140, 20),
        (620, 320,  140, 20),
        (760, 430,  110, 20),
        (300, 270,  100, 20),
        (500, 210,  100, 20),
        (700, 150,  200, 20),   # flag platform
    ],
    "coins": [
        # Above platform (200, 460)
        (215, 438), (240, 438), (265, 438),
        # Above platform (420, 390)
        (435, 368), (460, 368), (485, 368),
        # Above platform (620, 320)
        (635, 298), (660, 298),
        # Above platform (100, 360)
        (110, 338), (135, 338),
        # Above platform (500, 210)
        (510, 188), (535, 188),
    ],
    "enemies": [
        # (x, y,  patrol_left, patrol_right)
        (215, 424, 200, 350),   # patrols platform (200, 460)
        (635, 284, 620, 760),   # patrols platform (620, 320)
        (770, 394, 760, 870),   # patrols platform (760, 430)
    ],
    "flag": (780, 90),
}

LEVEL_2 = {
    "start": (50, 490),
    "platforms": [
        # ── Ground with gaps ────────────────────────────────────
        (  0, 560, 180, 40),
        (280, 560, 180, 40),
        (560, 560, 440, 40),
        # ── Floating ────────────────────────────────────────────
        (140, 460, 110, 20),
        (310, 390, 130, 20),
        (490, 320, 130, 20),
        (680, 430, 100, 20),
        (200, 300, 100, 20),
        (400, 240, 100, 20),
        (600, 170, 120, 20),
        (800, 110, 160, 20),   # flag platform
    ],
    "coins": [
        (150, 438), (170, 438),
        (320, 368), (345, 368), (370, 368),
        (500, 298), (525, 298), (550, 298),
        (410, 218), (435, 218),
        (610, 148), (635, 148), (660, 148),
    ],
    "enemies": [
        (300, 524, 280, 455),   # on ground segment (280, 560, 180)
        (580, 524, 560, 990),   # on ground segment (560, 560, 440)
        (320, 354, 310, 440),   # on platform (310, 390)
        (500, 284, 490, 620),   # on platform (490, 320)
        (690, 394, 680, 780),   # on platform (680, 430)
    ],
    "flag": (802, 50),
}

LEVEL_3 = {
    # Volcanic Crossing — two lava pits plus a wall-maze section on island 2.
    # Wall 1 rises from the ground (jump OVER it from the stepping stone).
    # Wall 2 hangs from the top (walk UNDER it at lower-platform height).
    # Navigate the two platforms between the walls to exit.  Chimp count: 4
    "start": (40, 472),
    "platforms": [
        # ── No ground — entire floor is lava ─────────────────────────────────
        # ── Tiny starting ledge ───────────────────────────────────────────────
        (  0, 520, 120, 20),
        # ── Ascending stepping stones ─────────────────────────────────────────
        (155, 460, 120, 20),
        ( 90, 340, 110, 20),
        # ── Launch pad for wall 1 ─────────────────────────────────────────────
        (315, 230, 100, 20),
        # ── Between-walls platforms ───────────────────────────────────────────
        (445, 205,  80, 20),
        (565, 480, 140, 20),
        # ── Ascent to flag ────────────────────────────────────────────────────
        (800, 480, 120, 20),
        (700, 370, 130, 20),
        (650, 280, 140, 20),
        (750, 205, 165, 20),   # flag platform
    ],
    # Wall 1: ground → y=330  (tall, open at TOP — player jumps OVER).
    #   From step-stone y=460 → peak y=310 → clears wall top 330. ✓
    # Wall 2: y=50  → y=400  (hangs, open at BOTTOM — player walks UNDER).
    #   On lower platform (y=480) player-top=432 > 400 → no collision. ✓
    #   On upper platform (y=415) player-top=367 < 400 → blocked, must descend.
    "walls": [
        (425, 130, 20, 430),   # wall 1: x:425-441, y:330-560
        (620, 50,  20, 350),   # wall 2: x:580-596, y:50-400
    ],
    "lava": [
        (0, 560, 1000, 40),    # full-width lava floor
    ],
    "coins": [
        # (0,520,120)    top=520  coin y=498  starting ledge
        (  5, 498), ( 35, 498), ( 65, 498), ( 95, 498),
        # (155,460,120)  top=460  coin y=438
        (160, 438), (192, 438), (228, 438), (260, 438),
        # (90,340,110)   top=340  coin y=340-22=318
        ( 95, 318), (128, 318), (162, 318), (192, 318),
        # (315,230,100)  top=230  coin y=230-22=208
        (320, 208), (348, 208), (380, 208), (408, 208),
        # (445,205,80)   top=205  coin y=183  — row removed (appeared doubled above y=208 row)
        # (565,480,140)  top=480  coin y=480-22=458
        (570, 458), (603, 458), (642, 458), (680, 458),
        # (800,480,120)  top=480  coin y=458
        (805, 458), (836, 458), (870, 458), (908, 458),
        # (700,370,130)  top=370  coin y=370-22=348
        (705, 348), (736, 348), (772, 348), (808, 348),
        # (650,280,140)  top=280  coin y=280-22=258
        (655, 258), (688, 258), (726, 258),
    ],
    "enemies": [
        # enemy y = platform_top - 36
        (160, 424, 155, 275),   # stepping stone (155,460,120)   y=424
        (570, 444, 565, 705),   # lower between walls (565,480,140)  y=444
        (805, 444, 800, 920),   # ascent hop (800,480,120)        y=444
        (705, 334, 700, 830),   # ascent hop (700,370,130)        y=334
    ],
    "flag": (780, 149),
}

LEVEL_4 = {
    # Demon's Stronghold — lava floor, two barrier walls block the path;
    # player must jump OVER each wall from the preceding platform.
    # The route zigzags up-right then up-left to the flag.  Chimp count: 6
    "start": (30, 510),
    "platforms": [
        # ── Ground ───────────────────────────────────────────────────────────
        (  0, 560,  90, 40),
        (910, 560,  90, 40),   # right safety net
        # ── Right-side ascent (left → right, gaining height) ─────────────────
        ( 80, 480, 110, 20),
        (195, 400, 130, 20),   # before wall 1  (right edge x=325, wall at 330)
        (345, 425, 120, 20),   # after  wall 1
        (525, 540, 120, 20),   # lower step (moved down 35 px)
        (620, 365, 120, 20),   # after  wall 2
        (770, 490, 170, 20),   # new platform)
        (760, 285, 120, 20),
        # ── Left-side descent to flag (right → left) ─────────────────────────
        (640, 205, 140, 20),
        (440, 145, 140, 20),
        (330, 205, 130, 20),
        (195, 145, 100, 20),
        ( 40,  85, 165, 20),   # flag platform
    ],
    # Wall 1: rises from lava/ground (top y=330) — player jumps OVER from (195,400).
    #   From y=400 → peak y=250 → clears wall top 330. ✓
    # Wall 2: hangs from top (bottom y=390) — player walks UNDER via (525,465).
    #   Platform (525,465) player-top=417 > 390 → fits under. ✓
    #   Platform (475,345) player-top=297 < 390 → blocked, must drop to (525,465).
    "walls": [
        (330, 330, 16, 230),   # wall 1  top y=330, bottom y=560 (taller)
        (600, 100, 16, 340),   # wall 2  top y=100, bottom y=440 (moved down 50 px)
    ],
    "lava": [
        (90, 560, 820, 40),
    ],
    "coins": [
        ( 85, 458), (115, 458), (155, 458), (185, 458),               # (80,480,110)   top=480
        (200, 378), (232, 378), (268, 378), (310, 378),               # (195,400,130)  top=400
        (350, 403), (382, 403), (415, 403), (450, 403),               # (345,425,120)  top=425
        (530, 518), (562, 518), (598, 518), (630, 518),               # (525,540,120)  top=540
        (625, 343), (657, 343), (692, 343), (725, 343),               # (620,365,120)  top=365
        (775, 468), (810, 468), (850, 468), (890, 468), (925, 468),   # (770,490,170)  top=490
        (765, 263), (797, 263), (828, 263), (862, 263),               # (760,285,120)  top=285
        (645, 183), (678, 183), (713, 183), (746, 183), (771, 183),   # (640,205,140)  top=205
        (445, 123), (477, 123), (508, 123), (541, 123), (568, 123),   # (440,145,140)  top=145
        (335, 183), (362, 183), (393, 183), (422, 183),               # (330,205,130)  top=205
        (200, 123), (228, 123), (258, 123), (285, 123),               # (195,145,100)  top=145
    ],
    "enemies": [
        ( 85, 444,  80, 190),   # (80,480,110)    y=444
        (200, 364, 195, 325),   # (195,400,130)   y=364
        (350, 389, 345, 465),   # (345,425,120)   y=389
        (765, 249, 760, 880),   # (760,285,120)   y=249
        ( 45,  49,  40, 205),   # (40,85,165)     y=49
    ],
    "flag": ( 60,  29),
}

LEVEL_5 = {
    # Inferno Summit — EXTREME.
    # Full lava floor, 18 narrow platforms (65-80 px wide), two barrier walls,
    # 7 enemies, and a zigzag path that doubles back across the screen.
    # Wall 1 (x=450, top y=200): player jumps OVER from platform at y=340.
    # Wall 2 (x=840, bottom y=400): player walks UNDER via lower step at y=450.
    "start": (20, 472),
    "platforms": [
        # ── Tiny starting ledge ───────────────────────────────────────────────
        (  0, 520,  75, 20),
        # ── Right-side zigzag ascent ──────────────────────────────────────────
        (115, 460,  65, 20),
        (210, 395,  65, 20),
        (305, 460,  65, 20),
        (390, 410,  65, 20),
        (590, 380,  65, 20),
        (890, 300,  65, 20),   # before wall 2 — must drop to lower step
        (800, 490,  120, 20),   # new platform
        (700, 450,  80, 20),   # lower step extended to screen edge
        (920, 380,  75, 20),   # after  wall 2
        # ── Left-side upper path to flag ─────────────────────────────────────
        (750, 200,  70, 20),
        (630, 230,  70, 20),
        (510, 160,  75, 20),
        (380, 220,  65, 20),
        (255, 160,  75, 20),
        (140, 220,  70, 20),
        ( 30, 160,  80, 20),   # flag platform
    ],
    "walls": [
        (840, 150, 16, 250),   # wall 2 only — top y=150, bottom y=400 (top trimmed)
    ],
    "lava": [
        (0, 560, 1000, 40),
    ],
    "coins": [
        (  5, 498), ( 32, 498), ( 58, 498),               # (0,520,75)      top=520
        (120, 438), (145, 438), (165, 438),               # (115,460,65)    top=460
        (215, 373), (238, 373), (258, 373),               # (210,395,65)    top=395
        (310, 438), (332, 438), (355, 438),               # (305,460,65)    top=460
        (395, 388), (415, 388), (440, 388),               # (390,410,65)    top=410
        (595, 358), (617, 358), (640, 358),               # (590,380,65)    top=380
        (895, 278), (918, 278), (942, 278),               # (890,300,65)    top=300
        (805, 468), (836, 468), (870, 468), (905, 468),   # (800,490,120)   top=490
        (705, 428), (730, 428), (758, 428),               # (700,450,80)    top=450
        (925, 358), (950, 358), (978, 358),               # (920,380,75)    top=380
        (755, 178), (778, 178), (802, 178),               # (750,200,70)    top=200
        (635, 208), (658, 208), (682, 208),               # (630,230,70)    top=230
        (515, 138), (540, 138), (568, 138),               # (510,160,75)    top=160
        (385, 198), (408, 198), (432, 198),               # (380,220,65)    top=220
        (260, 138), (285, 138), (312, 138),               # (255,160,75)    top=160
        (145, 198), (168, 198), (195, 198),               # (140,220,70)    top=220
    ],
    "enemies": [
        # enemy y = platform_top - 36
        (120, 424, 115, 180),   # (115,460,65)   y=424
        (215, 359, 210, 275),   # (210,395,65)   y=359
        (310, 424, 305, 370),   # (305,460,65)   y=424
        (635, 194, 630, 700),   # (630,230,70)   y=194
        ( 35, 124,  30, 110),   # (30,160,80)    y=124
    ],
    "flag": ( 50, 104),
}

LEVELS = [LEVEL_1, LEVEL_2, LEVEL_3, LEVEL_4, LEVEL_5]
