"""
Platformer Adventure
====================
Run:  python main.py
Requires: pygame  (pip install pygame)
"""

import sys
import json
import os
import random
from datetime import date

import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    WHITE, YELLOW, RED, GRAY, LIGHT_GRAY,
    STATE_MENU, STATE_LEVEL_SELECT, STATE_PLAYING,
    STATE_GAME_OVER, STATE_WIN, STATE_LEADERBOARD,
    STARTING_LIVES, STOMP_BONUS,
)
from sprites import Platform, Coin, Flag, Enemy, Wall, Lava
from player  import Player
from levels  import LEVELS

_HERE = os.path.dirname(os.path.abspath(__file__))
_LEADERBOARD_FILE = os.path.join(_HERE, "leaderboard.json")
_PROGRESS_FILE    = os.path.join(_HERE, "progress.json")

# Star thresholds: fraction of level bananas collected
_STAR_3 = 0.90
_STAR_2 = 0.50


class Game:
    """
    Top-level controller.  Manages:
      - game-state machine  (menu → playing → win / game_over → menu)
      - sprite groups
      - per-frame update and collision checks
      - all rendering
    """

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock  = pygame.time.Clock()

        self.font_large  = pygame.font.SysFont("Arial", 56, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 32)
        self.font_small  = pygame.font.SysFont("Arial", 22)
        self.font_star   = pygame.font.SysFont("Arial", 20, bold=True)

        self.state       = STATE_MENU
        self.level_index = 0
        self._sel        = 0          # highlighted button on level-select screen
        self.player: Player = None  # type: ignore[assignment]

        self.platforms   = pygame.sprite.Group()
        self.coins       = pygame.sprite.Group()
        self.enemies     = pygame.sprite.Group()
        self.lava        = pygame.sprite.Group()
        self.flag_group  = pygame.sprite.GroupSingle()
        self.all_sprites = pygame.sprite.Group()

        # Fixed star field for the menu background
        rng = random.Random(42)
        self._starfield = [
            (rng.randint(0, SCREEN_WIDTH),
             rng.randint(0, SCREEN_HEIGHT),
             rng.randint(1, 3))
            for _ in range(80)
        ]

        # Pre-rendered sky gradient — jungle atmosphere
        self._sky = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            t = y / SCREEN_HEIGHT
            pygame.draw.line(self._sky,
                             (int(28 + t * 62), int(88 + t * 62), int(72 - t * 42)),
                             (0, y), (SCREEN_WIDTH - 1, y))

        rng2 = random.Random(77)
        # Background jungle tree canopies
        self._bg_trees = [
            (rng2.randint(-30, SCREEN_WIDTH + 30),
             rng2.randint(320, 480),
             rng2.randint(50, 100))
            for _ in range(14)
        ]
        # Hanging vines from the top of the screen
        self._vines = [
            (rng2.randint(20, SCREEN_WIDTH - 20),
             rng2.randint(55, 210))
            for _ in range(10)
        ]

        # Per-level best star ratings (0-3) and level banana totals
        self._level_stars: list[int] = self._load_progress()
        self._level_total_coins: int = 0   # total bananas in current level

        # Leaderboard entries
        self._leaderboard: list[dict] = self._load_leaderboard()

    # ── Persistence ─────────────────────────────────────────────────────────

    def _load_progress(self) -> list[int]:
        try:
            with open(_PROGRESS_FILE) as f:
                data = json.load(f)
            stars = data.get("stars", [0] * len(LEVELS))
            # Pad in case LEVELS grew
            while len(stars) < len(LEVELS):
                stars.append(0)
            return stars
        except (FileNotFoundError, json.JSONDecodeError):
            return [0] * len(LEVELS)

    def _save_progress(self):
        with open(_PROGRESS_FILE, "w") as f:
            json.dump({"stars": self._level_stars}, f)

    def _load_leaderboard(self) -> list[dict]:
        try:
            with open(_LEADERBOARD_FILE) as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_leaderboard(self):
        with open(_LEADERBOARD_FILE, "w") as f:
            json.dump(self._leaderboard, f, indent=2)

    def _record_score(self, score: int):
        """Add score to leaderboard, keep top 10 sorted."""
        entry = {"score": score, "date": str(date.today())}
        self._leaderboard.append(entry)
        self._leaderboard.sort(key=lambda e: e["score"], reverse=True)
        self._leaderboard = self._leaderboard[:10]
        self._save_leaderboard()

    # ── Star calculation ─────────────────────────────────────────────────────

    def _calc_stars(self, level_index: int, coins_got: int) -> int:
        total = len(LEVELS[level_index]["coins"])
        if total == 0:
            return 1
        ratio = coins_got / total
        if ratio >= _STAR_3:
            return 3
        if ratio >= _STAR_2:
            return 2
        return 1

    # ── Level loading ────────────────────────────────────────────────────────

    def _load_level(self, index: int, carry_progress: bool = False):
        """Clear all sprite groups and populate them from level data."""
        saved_score = self.player.score if (carry_progress and self.player) else 0
        saved_lives = self.player.lives if (carry_progress and self.player) else float(STARTING_LIVES)

        for group in (self.platforms, self.coins, self.enemies, self.lava,
                      self.flag_group, self.all_sprites):
            group.empty()

        data = LEVELS[index]
        self.player = Player(*data["start"])
        if carry_progress:
            self.player.score = saved_score
            self.player.lives = saved_lives

        self._level_total_coins = len(data["coins"])

        for args in data["platforms"]:
            p = Platform(*args)
            self.platforms.add(p)
            self.all_sprites.add(p)

        for args in data.get("walls", []):
            w = Wall(*args)
            self.platforms.add(w)   # same physics as platforms
            self.all_sprites.add(w)

        for args in data.get("lava", []):
            lv = Lava(*args)
            self.lava.add(lv)
            self.all_sprites.add(lv)

        for pos in data["coins"]:
            c = Coin(*pos)
            self.coins.add(c)
            self.all_sprites.add(c)

        for args in data["enemies"]:
            e = Enemy(*args)
            self.enemies.add(e)
            self.all_sprites.add(e)

        f = Flag(*data["flag"])
        self.flag_group.add(f)
        self.all_sprites.add(f)
        self.all_sprites.add(self.player)

        self.level_index = index
        self.state = STATE_PLAYING

    # ── Main loop ────────────────────────────────────────────────────────────

    def run(self):
        while True:
            self.clock.tick(FPS)
            self._handle_events()

            if   self.state == STATE_PLAYING:
                self._update()
                self._draw_game()
            elif self.state == STATE_MENU:
                self._draw_menu()
            elif self.state == STATE_LEVEL_SELECT:
                self._draw_level_select()
            elif self.state == STATE_GAME_OVER:
                self._draw_game_over()
            elif self.state == STATE_WIN:
                self._draw_win()
            elif self.state == STATE_LEADERBOARD:
                self._draw_leaderboard()

            pygame.display.flip()

    # ── Event handling ───────────────────────────────────────────────────────

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                self._on_key(event.key)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._on_click(event.pos)

    def _on_key(self, key: int):
        """Route key presses based on current game state."""
        if self.state == STATE_MENU:
            if key == pygame.K_RETURN:
                self.state = STATE_LEVEL_SELECT
            elif key == pygame.K_l:
                self.state = STATE_LEADERBOARD

        elif self.state == STATE_LEVEL_SELECT:
            if key == pygame.K_LEFT:
                self._sel = max(0, self._sel - 1)
            elif key == pygame.K_RIGHT:
                self._sel = min(len(LEVELS) - 1, self._sel + 1)
            elif key == pygame.K_RETURN:
                self._load_level(self._sel)
            elif key == pygame.K_ESCAPE:
                self.state = STATE_MENU

        elif self.state == STATE_PLAYING:
            if key == pygame.K_ESCAPE:
                self.state = STATE_LEVEL_SELECT

        elif self.state in (STATE_GAME_OVER, STATE_WIN):
            if key == pygame.K_RETURN:
                self.state = STATE_LEVEL_SELECT

        elif self.state == STATE_LEADERBOARD:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.state = STATE_MENU

    # ── Update ───────────────────────────────────────────────────────────────

    def _update(self):
        self.enemies.update()
        self.lava.update()
        self.player.update(self.platforms)
        self._check_coin_pickup()
        self._check_enemy_contact()
        self._check_lava_contact()
        self._check_flag_reached()
        self._check_fallen_off()

    def _check_coin_pickup(self):
        collected = pygame.sprite.spritecollide(self.player, self.coins, True)
        for _ in collected:
            self.player.collect_coin()

    def _check_enemy_contact(self):
        hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        for enemy in hits:
            # Decision point 7: stomp (falling onto enemy top) vs side-hit
            if self._is_stomp(enemy):
                enemy.kill()
                self.player.vel_y    = -8       # small bounce after stomp
                self.player.score   += STOMP_BONUS
                self.player.lives   += 0.5      # reward: half a life per squish
            else:
                # Decision point 8: take_damage() internally checks invincibility
                if self.player.take_damage() and self.player.is_dead:
                    self._record_score(self.player.score)
                    self.state = STATE_GAME_OVER
                    return

    def _is_stomp(self, enemy: Enemy) -> bool:
        """Player stomps an enemy when falling and feet land above its centre."""
        return (self.player.vel_y > 0 and
                self.player.rect.bottom <= enemy.rect.centery + 12)

    def _check_flag_reached(self):
        if pygame.sprite.spritecollide(self.player, self.flag_group, False):
            # Award stars for this level based on bananas collected
            earned = self._calc_stars(self.level_index, self.player.coins_collected)
            if earned > self._level_stars[self.level_index]:
                self._level_stars[self.level_index] = earned
                self._save_progress()

            next_index = self.level_index + 1
            # Decision point 9: last level → win; otherwise load next level
            if next_index < len(LEVELS):
                self._load_level(next_index, carry_progress=True)
            else:
                self._record_score(self.player.score)
                self.state = STATE_WIN

    def _check_lava_contact(self):
        if pygame.sprite.spritecollide(self.player, self.lava, False):
            if self.player.take_damage():
                if self.player.is_dead:
                    self._record_score(self.player.score)
                    self.state = STATE_GAME_OVER
                else:
                    spawn = LEVELS[self.level_index]["start"]
                    self.player.rect.topleft = spawn
                    self.player.vel_x = self.player.vel_y = 0.0

    def _check_fallen_off(self):
        # Decision point 10: falling below the screen costs a life
        if self.player.rect.top > SCREEN_HEIGHT:
            if self.player.take_damage():
                if self.player.is_dead:
                    self._record_score(self.player.score)
                    self.state = STATE_GAME_OVER
                else:
                    spawn = LEVELS[self.level_index]["start"]
                    self.player.rect.topleft = spawn
                    self.player.vel_x = self.player.vel_y = 0.0

    # ── Level-select helpers ─────────────────────────────────────────────────

    def _level_btn_rects(self) -> list:
        btn_w, btn_h, gap = 148, 82, 18
        total = len(LEVELS) * btn_w + (len(LEVELS) - 1) * gap
        sx = (SCREEN_WIDTH - total) // 2
        return [pygame.Rect(sx + i * (btn_w + gap), 300, btn_w, btn_h)
                for i in range(len(LEVELS))]

    def _on_click(self, pos: tuple):
        if self.state == STATE_LEVEL_SELECT:
            for i, rect in enumerate(self._level_btn_rects()):
                if rect.collidepoint(pos):
                    self._sel = i
                    self._load_level(i)
                    return

    # ── Drawing ──────────────────────────────────────────────────────────────

    def _draw_game(self):
        self._draw_background()
        self.all_sprites.draw(self.screen)
        self._draw_hud()

    def _draw_background(self):
        self.screen.blit(self._sky, (0, 0))
        # Hanging vines from top
        for vx, vlen in self._vines:
            pygame.draw.line(self.screen, (32, 92, 22), (vx, 0), (vx, vlen), 3)
            pygame.draw.circle(self.screen, (52, 128, 36), (vx, vlen), 5)
        # Background jungle tree canopies (back to front, darkest first)
        for tx, ty, tr in self._bg_trees:
            pygame.draw.rect(self.screen, (40, 22, 7),
                             (tx - 7, ty, 14, SCREEN_HEIGHT - ty))
            pygame.draw.circle(self.screen, (16, 58, 16), (tx, ty), tr)
            pygame.draw.circle(self.screen, (26, 74, 20),
                               (tx - tr // 3, ty - tr // 4), int(tr * 0.72))
            pygame.draw.circle(self.screen, (20, 66, 18),
                               (tx + tr // 4, ty - tr // 3), int(tr * 0.62))
        # Foreground undergrowth strip at the bottom
        for tx, ty, tr in self._bg_trees[::2]:
            pygame.draw.ellipse(self.screen, (12, 50, 12),
                                (tx - tr, SCREEN_HEIGHT - 72, tr * 2, 90))

    def _draw_hud(self):
        """Semi-transparent top bar showing score, level, and lives."""
        overlay = pygame.Surface((SCREEN_WIDTH, 44), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        self.screen.blit(overlay, (0, 0))

        # Format lives: show integer if whole, one decimal if half
        lv = self.player.lives
        lives_txt = f"Lives: {int(lv)}" if lv == int(lv) else f"Lives: {lv:.1f}"

        score_s = self.font_small.render(f"Score: {self.player.score}", True, WHITE)
        level_s = self.font_small.render(
            f"Level {self.level_index + 1} / {len(LEVELS)}", True, YELLOW)
        lives_s = self.font_small.render(lives_txt, True, RED)

        self.screen.blit(score_s, (14, 12))
        self.screen.blit(level_s,
                         (SCREEN_WIDTH // 2 - level_s.get_width() // 2, 12))
        self.screen.blit(lives_s,
                         (SCREEN_WIDTH - lives_s.get_width() - 14, 12))

    def _draw_stars(self, cx: int, y: int, earned: int):
        """Draw 3 star symbols centred at cx, at vertical position y."""
        star_gap = 22
        sx = cx - star_gap
        for i in range(3):
            colour = YELLOW if i < earned else (60, 60, 90)
            s = self.font_star.render("★", True, colour)
            self.screen.blit(s, (sx + i * star_gap, y))

    def _draw_menu(self):
        self.screen.fill((15, 15, 55))
        for x, y, r in self._starfield:
            pygame.draw.circle(self.screen, WHITE, (x, y), r)

        self._blit_cx(self.font_large.render(TITLE,                    True, YELLOW),      180)
        self._blit_cx(self.font_medium.render("Press ENTER to Play",   True, WHITE),       310)
        self._blit_cx(self.font_small.render("Press L for Leaderboard", True, LIGHT_GRAY), 390)
        self._blit_cx(self.font_small.render(
            "Arrow keys / WASD to move   |   SPACE or W to jump   |   ESC to pause",
            True, LIGHT_GRAY), 490)

    def _draw_level_select(self):
        self.screen.fill((15, 15, 55))
        for x, y, r in self._starfield:
            pygame.draw.circle(self.screen, WHITE, (x, y), r)

        self._blit_cx(self.font_large.render("SELECT LEVEL", True, YELLOW), 160)
        self._blit_cx(
            self.font_small.render(
                "← → to choose   |   ENTER or click to play   |   ESC back",
                True, LIGHT_GRAY),
            240)

        for i, rect in enumerate(self._level_btn_rects()):
            selected = (i == self._sel)
            fill   = YELLOW          if selected else ( 40,  40,  90)
            border = WHITE           if selected else GRAY
            txt_c  = (15, 15, 15)   if selected else WHITE
            pygame.draw.rect(self.screen, fill,   rect)
            pygame.draw.rect(self.screen, border, rect, 3)
            lbl = self.font_medium.render(f"Level {i + 1}", True, txt_c)
            self.screen.blit(lbl, (rect.x + (rect.w - lbl.get_width())  // 2,
                                   rect.y + (rect.h - lbl.get_height()) // 2))
            # Stars below button
            self._draw_stars(rect.centerx, rect.bottom + 8, self._level_stars[i])

    def _draw_game_over(self):
        self.screen.fill((55, 5, 5))
        score = self.player.score if self.player else 0
        self._blit_cx(self.font_large.render("GAME OVER",                           True, RED),   210)
        self._blit_cx(self.font_medium.render(f"Final Score: {score}",              True, WHITE), 320)
        self._blit_cx(self.font_small.render("Press ENTER to return to menu",       True, GRAY),  450)

    def _draw_win(self):
        self.screen.fill((5, 55, 5))
        score = self.player.score if self.player else 0
        total_stars = sum(self._level_stars)
        self._blit_cx(self.font_large.render("YOU WIN!",                            True, YELLOW), 180)
        self._blit_cx(self.font_medium.render(f"Final Score: {score}",              True, WHITE),  290)
        stars_lbl = self.font_medium.render(f"Stars: {total_stars} / {len(LEVELS) * 3}", True, YELLOW)
        self._blit_cx(stars_lbl, 350)
        self._blit_cx(self.font_small.render("Press ENTER to return to menu",       True, GRAY),   450)

    def _draw_leaderboard(self):
        self.screen.fill((15, 15, 55))
        for x, y, r in self._starfield:
            pygame.draw.circle(self.screen, WHITE, (x, y), r)

        self._blit_cx(self.font_large.render("LEADERBOARD", True, YELLOW), 80)

        if not self._leaderboard:
            self._blit_cx(self.font_medium.render("No scores yet — go play!", True, GRAY), 280)
        else:
            col_x   = SCREEN_WIDTH // 2
            row_y   = 180
            row_gap = 38
            header = self.font_small.render(f"{'#':<4}{'Score':>8}    {'Date':<12}", True, LIGHT_GRAY)
            self.screen.blit(header, (col_x - header.get_width() // 2, row_y))
            row_y += row_gap

            for rank, entry in enumerate(self._leaderboard, 1):
                colour = YELLOW if rank == 1 else WHITE
                line = f"{rank:<4}{entry['score']:>8}    {entry.get('date','—'):<12}"
                surf = self.font_small.render(line, True, colour)
                self.screen.blit(surf, (col_x - surf.get_width() // 2, row_y))
                row_y += row_gap

        self._blit_cx(self.font_small.render("Press ENTER or ESC to go back", True, GRAY), 540)

    def _blit_cx(self, surface: pygame.Surface, y: int):
        """Blit *surface* horizontally centred at the given y coordinate."""
        self.screen.blit(surface,
                         (SCREEN_WIDTH // 2 - surface.get_width() // 2, y))


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    game = Game()
    game.run()
