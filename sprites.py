"""Non-player sprites: Platform, Coin, Flag, Enemy, Wall, Lava."""

import math
import pygame
from settings import (
    BROWN, DARK_BROWN, YELLOW, ORANGE, WHITE, GRAY, GREEN, DARK_GREEN,
    RED, BLACK,
    PURPLE, DARK_PURPLE, LAVA_RED, LAVA_ORANGE, LAVA_YELLOW,
    STONE_GRAY, STONE_DARK,
    STEEL_GRAY, STEEL_DARK, STEEL_LIGHT, RIVET_GOLD,
    CHIMP_DARK, CHIMP_MED, CHIMP_FACE,
    ENEMY_W, ENEMY_H, ENEMY_SPEED,
)


class Platform(pygame.sprite.Sprite):
    """Static terrain block the player (and enemies) walk on."""

    def __init__(self, x: int, y: int, width: int, height: int):
        super().__init__()
        self.image = pygame.Surface((width, height))
        _WD = (100, 58, 18)    # dark wood grain
        _WM = (138, 86, 34)    # mid wood
        _WL = (168, 112, 52)   # light highlight
        _MD = ( 34, 85, 24)    # dark moss
        _ML = ( 65, 138, 40)   # bright moss
        self.image.fill(_WM)
        # Horizontal wood grain
        for gy in range(0, height, 6):
            pygame.draw.line(self.image, _WD, (0, gy), (width, gy), 1)
        for gy in range(3, height, 6):
            pygame.draw.line(self.image, _WL, (0, gy), (width, gy), 1)
        # Plank dividers
        for px in range(24, width, 24):
            pygame.draw.line(self.image, _WD, (px, 0), (px, height), 2)
        # Border
        pygame.draw.rect(self.image, _WD, (0, 0, width, height), 2)
        # Moss strip on top with bumps
        pygame.draw.rect(self.image, _MD, (0, 0, width, 5))
        pygame.draw.rect(self.image, _ML, (1, 0, width - 2, 3))
        for bx in range(6, width - 3, 14):
            pygame.draw.circle(self.image, _ML, (bx, 1), 3)
        self.rect = self.image.get_rect(topleft=(x, y))


class Coin(pygame.sprite.Sprite):
    """Collectible banana — worth COIN_VALUE points when touched by the player."""

    def __init__(self, x: int, y: int):
        super().__init__()
        self.image = pygame.Surface((22, 22), pygame.SRCALPHA)
        _BY = (255, 218,  28)   # banana yellow
        _BG = (198, 152,   8)   # gold underside shading
        _BT = ( 58,  36,   3)   # dark outline / tip
        # Outer crescent polygon (convex edge of banana)
        outer = [
            ( 3, 20), ( 2, 15), ( 2, 10), ( 4,  6),
            ( 7,  3), (11,  1), (15,  2), (18,  4), (19,  7),
        ]
        # Inner crescent polygon (concave edge, traces back)
        inner = [
            (17,  9), (14,  9), (11,  9), ( 8, 11),
            ( 6, 14), ( 5, 17), ( 4, 20),
        ]
        banana = outer + inner
        pygame.draw.polygon(self.image, _BT, banana)          # dark outline
        # Slightly inset yellow fill
        fill = [
            ( 4, 19), ( 3, 15), ( 3, 10), ( 5,  7),
            ( 8,  4), (11,  2), (15,  3), (17,  5), (18,  8),
            (16,  9), (13,  9), (10, 10), ( 8, 12),
            ( 6, 15), ( 6, 18), ( 5, 19),
        ]
        pygame.draw.polygon(self.image, _BY, fill)
        # Gold shading on underside curve
        pygame.draw.lines(self.image, _BG, False,
                          [(18, 8), (16, 9), (13, 9), (10, 10), (8, 12), (6, 15)], 2)
        # Tips
        pygame.draw.circle(self.image, _BT, ( 3, 20), 2)
        pygame.draw.circle(self.image, _BT, (19,  7), 2)
        # Stem nub at top tip
        pygame.draw.line(self.image, _BT, (19, 7), (21, 4), 2)
        self.rect = self.image.get_rect(topleft=(x, y))


class Flag(pygame.sprite.Sprite):
    """Level-exit marker — touching this completes the current level."""

    def __init__(self, x: int, y: int):
        super().__init__()
        self.image = pygame.Surface((24, 56), pygame.SRCALPHA)
        pygame.draw.rect(self.image, GRAY,  (10,  0,  4, 56))
        pygame.draw.polygon(self.image, GREEN, [(14, 2), (14, 22), (24, 12)])
        self.rect = self.image.get_rect(topleft=(x, y))


class Enemy(pygame.sprite.Sprite):
    """Patrolling chimp enemy that reverses direction at its patrol boundaries."""

    def __init__(self, x: int, y: int, patrol_left: int, patrol_right: int):
        super().__init__()
        self.image = pygame.Surface((ENEMY_W, ENEMY_H), pygame.SRCALPHA)
        self._render()
        self.rect         = self.image.get_rect(topleft=(x, y))
        self._fx          = float(x)   # accumulate fractional movement
        self.direction    = 1
        self.patrol_left  = patrol_left
        self.patrol_right = patrol_right

    def _render(self):
        self.image.fill((0, 0, 0, 0))

        # Arms raised above head
        pygame.draw.line(self.image, CHIMP_DARK, ( 9, 17), ( 3,  5), 5)
        pygame.draw.line(self.image, CHIMP_DARK, ( 3,  5), ( 5,  1), 4)
        pygame.draw.line(self.image, CHIMP_DARK, (27, 17), (33,  5), 5)
        pygame.draw.line(self.image, CHIMP_DARK, (33,  5), (31,  1), 4)
        # Hands at top of arms
        pygame.draw.circle(self.image, CHIMP_FACE, ( 4,  2), 4)
        pygame.draw.circle(self.image, CHIMP_FACE, (32,  2), 4)

        # Body
        pygame.draw.ellipse(self.image, CHIMP_DARK, (5, 19, 26, 15))
        pygame.draw.ellipse(self.image, CHIMP_MED,  (9, 21, 18, 11))

        # Head
        pygame.draw.circle(self.image, CHIMP_DARK, (18, 13), 10)

        # Ears
        pygame.draw.circle(self.image, CHIMP_DARK, ( 8, 13), 3)
        pygame.draw.circle(self.image, CHIMP_FACE, ( 8, 13), 2)
        pygame.draw.circle(self.image, CHIMP_DARK, (28, 13), 3)
        pygame.draw.circle(self.image, CHIMP_FACE, (28, 13), 2)

        # Face
        pygame.draw.ellipse(self.image, CHIMP_FACE, (11,  9, 14, 12))

        # Eyes with shine
        pygame.draw.circle(self.image, CHIMP_DARK, (15, 13), 2)
        pygame.draw.circle(self.image, CHIMP_DARK, (21, 13), 2)
        pygame.draw.circle(self.image, WHITE,      (14, 12), 1)
        pygame.draw.circle(self.image, WHITE,      (20, 12), 1)

        # Nostrils
        pygame.draw.circle(self.image, CHIMP_DARK, (16, 17), 1)
        pygame.draw.circle(self.image, CHIMP_DARK, (20, 17), 1)

        # Grinning mouth
        pygame.draw.arc(self.image, CHIMP_DARK, (11, 17, 14, 6), 0, math.pi, 2)
        pygame.draw.rect(self.image, (240, 235, 225), (13, 19, 10, 3))

    def update(self):
        """Move horizontally and reverse direction at patrol boundaries."""
        self._fx      += ENEMY_SPEED * self.direction
        self.rect.x    = int(self._fx)
        if self.rect.left  <= self.patrol_left:
            self.direction =  1
            self._fx       = float(self.patrol_left)
        if self.rect.right >= self.patrol_right:
            self.direction = -1
            self._fx       = float(self.patrol_right - ENEMY_W)


class Wall(pygame.sprite.Sprite):
    """Vertical stone barrier — solid from all sides, enables wall-jumping."""

    def __init__(self, x: int, y: int, width: int, height: int):
        super().__init__()
        self.image = pygame.Surface((width, height))
        _BD = ( 50, 28,  8)    # dark bark
        _BM = ( 86, 52, 20)    # mid bark
        _BL = (116, 76, 36)    # light bark
        _MO = ( 42, 95, 28)    # moss
        self.image.fill(_BM)
        # Vertical bark texture
        for bx in range(0, width, 3):
            col = _BD if bx % 6 == 0 else _BL
            pygame.draw.line(self.image, col, (bx, 0), (bx, height), 1)
        # Horizontal bark rings
        for by in range(0, height, 38):
            pygame.draw.line(self.image, _BD, (0, by), (width, by), 2)
        # Tree knots
        for ky in range(18, height, 55):
            pygame.draw.ellipse(self.image, _BD, (1, ky, width - 2, 7))
            pygame.draw.ellipse(self.image, _BL, (2, ky + 1, width - 4, 3))
        # Moss patches on edges
        for my in range(0, height, 25):
            pygame.draw.rect(self.image, _MO, (0, my, 3, 7))
            if my + 13 < height:
                pygame.draw.rect(self.image, _MO, (width - 3, my + 13, 3, 7))
        pygame.draw.rect(self.image, _BD, (0, 0, width, height), 1)
        self.rect = self.image.get_rect(topleft=(x, y))


class Lava(pygame.sprite.Sprite):
    """Animated lava hazard — kills the player on contact."""

    def __init__(self, x: int, y: int, width: int, height: int):
        super().__init__()
        self._w    = width
        self._h    = height
        self._tick = 0
        self.image = self._make_frame()
        self.rect  = self.image.get_rect(topleft=(x, y))

    def _make_frame(self) -> pygame.Surface:
        surf = pygame.Surface((self._w, self._h))
        surf.fill(LAVA_RED)
        t = self._tick
        for px in range(self._w):
            wave  = int(3 * math.sin(px * 0.25 + t * 0.15))
            crest = max(0, 4 + wave)
            pygame.draw.line(surf, LAVA_YELLOW, (px, 0),     (px, crest))
            pygame.draw.line(surf, LAVA_ORANGE, (px, crest), (px, self._h // 2))
        for i in range(3):
            bx = (self._w * i // 3 + t * 2) % self._w
            pygame.draw.circle(surf, LAVA_ORANGE, (bx, self._h // 4), 4)
            pygame.draw.circle(surf, LAVA_YELLOW, (bx, self._h // 4), 2)
        return surf

    def update(self):
        self._tick = (self._tick + 1) % 120
        self.image = self._make_frame()
