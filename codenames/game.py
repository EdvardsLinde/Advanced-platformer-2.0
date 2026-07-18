"""Pure game-logic for a Codenames room. No networking here, so it can be
unit-tested and reasoned about in isolation from Flask/Socket.IO."""

import random
import string
import time
from dataclasses import dataclass, field

from words import WORDS

BOARD_SIZE = 25
TEAMS = ("red", "blue")
DEFAULT_TURN_SECONDS = 120


class GameError(Exception):
    """Raised for invalid client actions (bad move, wrong turn, etc)."""


@dataclass
class Card:
    word: str
    color: str  # 'red' | 'blue' | 'neutral' | 'assassin'
    revealed: bool = False

    def public_dict(self, reveal_color):
        return {
            "word": self.word,
            "revealed": self.revealed,
            "color": self.color if (self.revealed or reveal_color) else None,
        }


@dataclass
class Player:
    sid: str
    name: str
    team: str = None      # 'red' | 'blue' | None
    role: str = None      # 'spymaster' | 'operative' | None

    def public_dict(self):
        return {"name": self.name, "team": self.team, "role": self.role}


def _new_code():
    return "".join(random.choices(string.ascii_uppercase, k=4))


class Room:
    def __init__(self, code=None, turn_seconds=DEFAULT_TURN_SECONDS):
        self.code = code or _new_code()
        self.host_sid = None
        self.players = {}  # sid -> Player
        self.board = []
        self.status = "lobby"  # 'lobby' | 'playing' | 'ended'
        self.turn_team = None
        self.phase = None  # 'clue' | 'guess'
        self.clue = None  # {"word": str, "number": int, "guesses_left": int, "unlimited": bool}
        self.remaining = {"red": 0, "blue": 0}
        self.winner = None
        self.win_reason = None
        self.log = []
        self.turn_deadline = None
        self.turn_seconds = turn_seconds
        self.created_at = time.time()

    # -- players -----------------------------------------------------
    def add_player(self, sid, name):
        if sid not in self.players:
            if not self.players:
                self.host_sid = sid
            self.players[sid] = Player(sid=sid, name=name[:20] or "Player")
        return self.players[sid]

    def remove_player(self, sid):
        self.players.pop(sid, None)
        if self.host_sid == sid:
            self.host_sid = next(iter(self.players), None)

    def set_team(self, sid, team):
        if team not in TEAMS:
            raise GameError("Invalid team")
        player = self.players[sid]
        player.team = team
        player.role = None

    def set_role(self, sid, role):
        if role not in ("spymaster", "operative"):
            raise GameError("Invalid role")
        player = self.players[sid]
        if not player.team:
            raise GameError("Join a team first")
        if role == "spymaster":
            for p in self.players.values():
                if p.team == player.team and p.role == "spymaster" and p.sid != sid:
                    p.role = "operative"
        player.role = role

    def _spymaster(self, team):
        for p in self.players.values():
            if p.team == team and p.role == "spymaster":
                return p
        return None

    def can_start(self):
        for team in TEAMS:
            members = [p for p in self.players.values() if p.team == team]
            if len(members) < 2:
                return False
            if not any(p.role == "spymaster" for p in members):
                return False
        return True

    # -- game lifecycle -----------------------------------------------
    def start_game(self, sid):
        if sid != self.host_sid:
            raise GameError("Only the host can start the game")
        if not self.can_start():
            raise GameError("Each team needs a spymaster and at least one operative")

        words = random.sample(WORDS, BOARD_SIZE)
        first_team = random.choice(TEAMS)
        second_team = "blue" if first_team == "red" else "red"
        colors = (
            [first_team] * 9
            + [second_team] * 8
            + ["neutral"] * 7
            + ["assassin"] * 1
        )
        random.shuffle(colors)
        self.board = [Card(word=w, color=c) for w, c in zip(words, colors)]

        self.status = "playing"
        self.turn_team = first_team
        self.phase = "clue"
        self.clue = None
        self.remaining = {"red": colors.count("red"), "blue": colors.count("blue")}
        self.winner = None
        self.win_reason = None
        self.log = [f"{first_team.capitalize()} team goes first."]
        self._reset_deadline()

    def restart_game(self, sid):
        if sid != self.host_sid:
            raise GameError("Only the host can restart the game")
        self.status = "lobby"
        self.board = []
        self.turn_team = None
        self.phase = None
        self.clue = None
        self.winner = None
        self.win_reason = None
        self.log = []
        self.turn_deadline = None

    def _reset_deadline(self):
        self.turn_deadline = time.time() + self.turn_seconds

    def _require_playing(self):
        if self.status != "playing":
            raise GameError("Game is not in progress")

    def give_clue(self, sid, word, number):
        self._require_playing()
        player = self.players.get(sid)
        if not player or player.team != self.turn_team or player.role != "spymaster":
            raise GameError("It's not your turn to give a clue")
        if self.phase != "clue":
            raise GameError("A clue has already been given this turn")
        word = (word or "").strip()
        if not word:
            raise GameError("Clue cannot be empty")
        if not (0 <= number <= 9):
            raise GameError("Clue number must be between 0 and 9")
        board_words = {c.word.upper() for c in self.board}
        if word.upper() in board_words:
            raise GameError("Clue word cannot be a word on the board")

        unlimited = number == 0
        self.clue = {
            "word": word,
            "number": number,
            "guesses_left": BOARD_SIZE if unlimited else number + 1,
            "unlimited": unlimited,
        }
        self.phase = "guess"
        self._reset_deadline()
        self.log.append(f"{self.turn_team.capitalize()} spymaster's clue: {word} ({number})")

    def reveal_card(self, sid, index):
        self._require_playing()
        player = self.players.get(sid)
        if not player or player.team != self.turn_team or player.role != "operative":
            raise GameError("It's not your turn to guess")
        if self.phase != "guess":
            raise GameError("Waiting for a clue")
        if not (0 <= index < len(self.board)):
            raise GameError("Invalid card")
        card = self.board[index]
        if card.revealed:
            raise GameError("Card already revealed")

        card.revealed = True
        team = self.turn_team
        self.log.append(f"{player.name} revealed \"{card.word}\" ({card.color}).")

        if card.color == "assassin":
            self._end_game(loser=team, reason="assassin")
            return

        if card.color in ("red", "blue"):
            self.remaining[card.color] -= 1
            if self.remaining[card.color] == 0:
                self._end_game(winner=card.color, reason="all_found")
                return

        if card.color == team:
            self.clue["guesses_left"] -= 1
            if self.clue["guesses_left"] <= 0:
                self._switch_turn()
        else:
            # wrong team's word or neutral: turn ends immediately
            self._switch_turn()

    def end_turn(self, sid):
        self._require_playing()
        player = self.players.get(sid)
        if not player or player.team != self.turn_team:
            raise GameError("It's not your turn")
        if self.phase != "guess":
            raise GameError("No active guesses to end")
        self.log.append(f"{player.name} ended the team's turn.")
        self._switch_turn()

    def timeout_turn(self):
        self._require_playing()
        self.log.append(f"{self.turn_team.capitalize()} team ran out of time.")
        self._switch_turn()

    def _switch_turn(self):
        self.turn_team = "blue" if self.turn_team == "red" else "red"
        self.phase = "clue"
        self.clue = None
        self._reset_deadline()

    def _end_game(self, reason, winner=None, loser=None):
        self.status = "ended"
        self.winner = winner or ("blue" if loser == "red" else "red")
        self.win_reason = reason
        self.turn_deadline = None
        if reason == "assassin":
            self.log.append(
                f"{loser.capitalize()} team hit the assassin! {self.winner.capitalize()} team wins."
            )
        else:
            self.log.append(f"{self.winner.capitalize()} team found all their words and wins!")

    # -- serialization --------------------------------------------------
    def public_dict(self, sid):
        player = self.players.get(sid)
        is_spymaster = bool(player and player.role == "spymaster")
        return {
            "code": self.code,
            "status": self.status,
            "hostSid": self.host_sid,
            "you": sid,
            "players": [p.public_dict() | {"sid": p.sid} for p in self.players.values()],
            "canStart": self.can_start(),
            "board": [c.public_dict(is_spymaster) for c in self.board],
            "turnTeam": self.turn_team,
            "phase": self.phase,
            "clue": self.clue,
            "remaining": self.remaining,
            "winner": self.winner,
            "winReason": self.win_reason,
            "log": self.log[-50:],
            "turnDeadline": self.turn_deadline,
            "turnSeconds": self.turn_seconds,
        }


class RoomRegistry:
    def __init__(self):
        self._rooms = {}

    def create(self, turn_seconds=DEFAULT_TURN_SECONDS):
        while True:
            code = _new_code()
            if code not in self._rooms:
                break
        room = Room(code=code, turn_seconds=turn_seconds)
        self._rooms[code] = room
        return room

    def get(self, code):
        return self._rooms.get((code or "").upper())

    def drop_empty(self):
        empty = [c for c, r in self._rooms.items() if not r.players]
        for c in empty:
            del self._rooms[c]

    def all_rooms(self):
        return list(self._rooms.values())
