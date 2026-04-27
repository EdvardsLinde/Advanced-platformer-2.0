"""Player sprite — keyboard input, physics, platform collision, and damage."""

import pygame
from settings import (
    PLAYER_W, PLAYER_H, PLAYER_SPEED,
    JUMP_FORCE, GRAVITY, MAX_FALL_VEL,
    STARTING_LIVES, INVINCIBILITY_FRAMES, COIN_VALUE,
)


class Player(pygame.sprite.Sprite):
    """Controllable character driven by arrow keys / WASD."""

    def __init__(self, x: int, y: int):
        super().__init__()
        self.image     = pygame.Surface((PLAYER_W, PLAYER_H), pygame.SRCALPHA)
        self.facing    = 1          # 1 = right, -1 = left (used for eye direction)
        self._render(hurt=False)
        self.rect      = self.image.get_rect(topleft=(x, y))

        self.vel_x      = 0.0
        self.vel_y      = 0.0
        self.on_ground  = False
        self.on_wall    = False
        self.wall_dir   = 0         # +1 push right, -1 push left
        self.lives           = float(STARTING_LIVES)
        self.score           = 0
        self.coins_collected = 0    # bananas collected this level run
        self.invincible      = 0    # countdown frames of post-hit invincibility

    # ── Rendering ────────────────────────────────────────────────────────────

    def _render(self, hurt: bool):
        """Redraw as a realistic silverback gorilla; flashes pale when invincible."""
        self.image.fill((0, 0, 0, 0))
        W, H = PLAYER_W, PLAYER_H   # 36, 48

        FUR    = (185, 190, 215) if hurt else ( 46,  38,  30)   # main dark fur
        SILVER = (195, 200, 220) if hurt else (120, 116, 110)   # silverback
        SKIN   = (185, 190, 215) if hurt else ( 36,  28,  20)   # bare face skin
        MUZ    = (185, 190, 215) if hurt else ( 75,  60,  45)   # muzzle
        DARK   = ( 16,  12,   8)                                 # near-black detail
        EYE    = (  5,   5,   7)

        # ── Long arms (drawn behind body) ────────────────────────────────────
        pygame.draw.polygon(self.image, FUR, [( 1, 20), ( 7, 20), ( 8, 41), ( 0, 42)])
        pygame.draw.ellipse(self.image, SILVER, ( 0, 39, 9, 5))   # left knuckles
        pygame.draw.polygon(self.image, FUR, [(W-1, 20), (W-7, 20), (W-8, 41), (W, 42)])
        pygame.draw.ellipse(self.image, SILVER, (W-9, 39, 9, 5))  # right knuckles

        # ── Barrel chest body ─────────────────────────────────────────────────
        pygame.draw.ellipse(self.image, FUR,    ( 2, 18, W-4, 28))
        pygame.draw.ellipse(self.image, SILVER, ( 7, 21,  22, 18))  # silverback patch

        # ── Large head with sagittal crest ───────────────────────────────────
        pygame.draw.circle(self.image, FUR,  (W // 2, 12), 13)
        pygame.draw.ellipse(self.image, FUR, (12,  0, 12,  8))     # crest bump

        # Heavy brow ridge (dark arch, then fur-coloured fill)
        pygame.draw.ellipse(self.image, DARK, ( 4,  4, 28, 14))
        pygame.draw.ellipse(self.image, FUR,  ( 5,  5, 26, 13))

        # Bare face skin inside brow
        pygame.draw.ellipse(self.image, SKIN, ( 8, 10, 20, 16))

        # Muzzle protrusion
        pygame.draw.ellipse(self.image, MUZ, ( 9, 16, 18, 10))

        # Deep-set eyes under brow
        ex = self.facing
        pygame.draw.circle(self.image, EYE,           (13 + ex, 13), 2)
        pygame.draw.circle(self.image, EYE,           (23 + ex, 13), 2)
        pygame.draw.circle(self.image, (225, 228, 240), (12 + ex, 12), 1)  # highlight
        pygame.draw.circle(self.image, (225, 228, 240), (22 + ex, 12), 1)

        # Inner brow shadow (angled inward for serious expression)
        pygame.draw.line(self.image, DARK, (10, 12), (15, 10), 2)
        pygame.draw.line(self.image, DARK, (21, 10), (26, 12), 2)

        # Wide flat nose + nostrils
        pygame.draw.ellipse(self.image, MUZ,  (10, 18, 16,  8))
        pygame.draw.circle(self.image,  DARK, (13, 21),       2)
        pygame.draw.circle(self.image,  DARK, (23, 21),       2)

        # Closed mouth line
        pygame.draw.line(self.image, DARK, (12, 25), (24, 25), 1)

        # ── Short sturdy legs + feet ──────────────────────────────────────────
        pygame.draw.rect(self.image,    FUR, ( 8, 42, 9, 7))
        pygame.draw.ellipse(self.image, FUR, ( 6, 46, 12, 4))   # left foot
        pygame.draw.rect(self.image,    FUR, (19, 42, 9, 7))
        pygame.draw.ellipse(self.image, FUR, (18, 46, 12, 4))   # right foot

    # ── Update (called once per frame) ───────────────────────────────────────

    def update(self, platforms: pygame.sprite.Group):
        self._process_input()
        self._apply_gravity()
        self._move_and_collide(platforms)
        self._tick_invincibility()

    def _process_input(self):
        """Read keyboard state and set horizontal velocity / jump impulse."""
        keys = pygame.key.get_pressed()
        self.vel_x = 0.0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x =  PLAYER_SPEED
            self.facing =  1

        # Decision point 1: jump on ground, or wall-jump when pressing a wall in the air
        jump_pressed = (keys[pygame.K_SPACE] or
                        keys[pygame.K_UP]    or
                        keys[pygame.K_w])
        if jump_pressed and (self.on_ground or self.on_wall):
            self.vel_y     = JUMP_FORCE
            self.on_ground = False
            if self.on_wall and not self.on_ground:
                self.vel_x   = self.wall_dir * PLAYER_SPEED
                self.on_wall = False

    def _apply_gravity(self):
        """Accelerate downward each frame, capped at terminal velocity."""
        # Decision point 2: cap fall speed so the player never clips through floors
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_VEL)

    def _move_and_collide(self, platforms: pygame.sprite.Group):
        # ── Horizontal pass ──────────────────────────────────────────────────
        self.on_wall = False
        self.rect.x += int(self.vel_x)
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                # Decision point 3: push player out left or right; track wall contact
                if self.vel_x > 0:
                    self.rect.right = plat.rect.left
                    if not self.on_ground:
                        self.on_wall  = True
                        self.wall_dir = -1  # wall on right → bounce left
                else:
                    self.rect.left  = plat.rect.right
                    if not self.on_ground:
                        self.on_wall  = True
                        self.wall_dir =  1  # wall on left → bounce right

        # ── Vertical pass ────────────────────────────────────────────────────
        self.rect.y += int(self.vel_y)
        self.on_ground = False
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                # Decision point 4: landing vs head-bump
                if self.vel_y >= 0:
                    self.rect.bottom = plat.rect.top
                    self.on_ground   = True
                    self.vel_y       = 0.0
                else:
                    self.rect.top = plat.rect.bottom
                    self.vel_y    = 0.0

    def _tick_invincibility(self):
        if self.invincible > 0:
            self.invincible -= 1
            # Decision point 5: blink every 10 frames while invincible
            self._render(hurt=(self.invincible // 10) % 2 == 0)
        else:
            self._render(hurt=False)

    # ── Public API ───────────────────────────────────────────────────────────

    def take_damage(self) -> bool:
        """Remove one life if not currently invincible.
        Returns True when damage was actually applied."""
        # Decision point 6: ignore hits during invincibility window
        if self.invincible > 0:
            return False
        self.lives      -= 1
        self.invincible  = INVINCIBILITY_FRAMES
        return True

    def collect_coin(self):
        self.score           += COIN_VALUE
        self.coins_collected += 1

    @property
    def is_dead(self) -> bool:
        return self.lives <= 0
