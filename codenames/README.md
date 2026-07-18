# Codenames (digital, online multiplayer)

A browser-based, real-time multiplayer version of Codenames. Each player joins
from their own device using a shared room code; the board and turn state sync
live over WebSockets.

## Setup

```bash
cd codenames
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The server starts on `http://localhost:5000`. Share that address (or your
machine's LAN IP, e.g. `http://192.168.1.23:5000`) with the other players so
everyone can join from their own browser.

## How to play

1. One player creates a room and shares the 4-letter room code.
2. Everyone else joins that code with their name.
3. Each player picks a team (red/blue) and a role. Each team needs exactly one
   **spymaster** and at least one **operative**.
4. The host clicks **Start Game** once both teams are ready.
5. On your team's turn, the spymaster gives a one-word clue and a number
   (e.g. "OCEAN 2"). Operatives then click cards to guess:
   - Guessing correctly lets you keep guessing (up to number + 1 guesses).
   - Guessing a neutral or the other team's word ends your turn immediately.
   - Guessing the **assassin** ends the game instantly — the other team wins.
   - A clue number of `0` means "unlimited guesses" for that turn.
6. First team to reveal all of their words wins. Each turn has a time limit;
   running out of time passes the turn to the other team.

## Project layout

```
app.py            Flask + Socket.IO server: HTTP routes and realtime events
game.py           Pure game/state-machine logic (no networking) — unit tested
words.py          Word pool used to fill the 25-card board
templates/        index.html (create/join) and room.html (game screen)
static/           CSS, client-side JS, and a vendored Socket.IO client
tests/            pytest suite for game.py
```

## Running tests

```bash
pip install -r requirements.txt
pytest tests/
```
