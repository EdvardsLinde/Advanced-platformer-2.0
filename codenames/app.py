"""Flask + Socket.IO server for a multiplayer, browser-based Codenames game.

Run with:  python app.py
Then open http://localhost:5000 in one browser tab per player.
"""

import threading
import time

from flask import Flask, redirect, render_template, request, url_for
from flask_socketio import SocketIO, join_room

from game import DEFAULT_TURN_SECONDS, GameError, RoomRegistry

app = Flask(__name__)
app.config["SECRET_KEY"] = "codenames-dev-secret"
socketio = SocketIO(app, async_mode="threading", cors_allowed_origins="*")

registry = RoomRegistry()
sid_to_room = {}  # sid -> room code
game_lock = threading.Lock()


# --------------------------------------------------------------------------
# HTTP routes
# --------------------------------------------------------------------------
@app.route("/")
def index():
    error = request.args.get("error")
    return render_template("index.html", error=error)


@app.route("/create-room", methods=["POST"])
def create_room():
    name = request.form.get("name", "").strip()
    if not name:
        return redirect(url_for("index", error="Enter your name"))
    with game_lock:
        room = registry.create(turn_seconds=DEFAULT_TURN_SECONDS)
    return redirect(url_for("room_page", code=room.code, name=name))


@app.route("/join-room", methods=["POST"])
def join_room_route():
    name = request.form.get("name", "").strip()
    code = request.form.get("code", "").strip().upper()
    if not name or not code:
        return redirect(url_for("index", error="Enter your name and a room code"))
    with game_lock:
        room = registry.get(code)
    if not room:
        return redirect(url_for("index", error=f"Room {code} not found"))
    return redirect(url_for("room_page", code=code, name=name))


@app.route("/room/<code>")
def room_page(code):
    code = code.upper()
    name = request.args.get("name", "").strip()
    with game_lock:
        room = registry.get(code)
    if not room:
        return redirect(url_for("index", error=f"Room {code} not found"))
    if not name:
        return redirect(url_for("index", error="Enter your name"))
    return render_template("room.html", code=code, name=name)


# --------------------------------------------------------------------------
# Socket.IO events
# --------------------------------------------------------------------------
def broadcast_state(room):
    for sid in list(room.players.keys()):
        socketio.emit("state", room.public_dict(sid), room=sid)


def emit_error(message):
    socketio.emit("error", {"message": message}, room=request.sid)


@socketio.on("join")
def on_join(data):
    code = (data or {}).get("code", "").strip().upper()
    name = (data or {}).get("name", "").strip() or "Player"
    with game_lock:
        room = registry.get(code)
        if not room:
            emit_error(f"Room {code} no longer exists")
            return
        room.add_player(request.sid, name)
        sid_to_room[request.sid] = code
        join_room(code)
        broadcast_state(room)


@socketio.on("set_team")
def on_set_team(data):
    team = (data or {}).get("team")
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.set_team(request.sid, team)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("set_role")
def on_set_role(data):
    role = (data or {}).get("role")
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.set_role(request.sid, role)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("start_game")
def on_start_game(_data=None):
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.start_game(request.sid)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("restart_game")
def on_restart_game(_data=None):
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.restart_game(request.sid)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("give_clue")
def on_give_clue(data):
    word = (data or {}).get("word", "")
    try:
        number = int((data or {}).get("number", -1))
    except (TypeError, ValueError):
        number = -1
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.give_clue(request.sid, word, number)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("reveal_card")
def on_reveal_card(data):
    try:
        index = int((data or {}).get("index", -1))
    except (TypeError, ValueError):
        index = -1
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.reveal_card(request.sid, index)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("end_turn")
def on_end_turn(_data=None):
    with game_lock:
        room = registry.get(sid_to_room.get(request.sid))
        if not room:
            return
        try:
            room.end_turn(request.sid)
        except GameError as e:
            emit_error(str(e))
            return
        broadcast_state(room)


@socketio.on("disconnect")
def on_disconnect():
    with game_lock:
        code = sid_to_room.pop(request.sid, None)
        room = registry.get(code) if code else None
        if room:
            room.remove_player(request.sid)
            broadcast_state(room)
            registry.drop_empty()


# --------------------------------------------------------------------------
# Background timer: ends a team's turn if they run out of time.
# --------------------------------------------------------------------------
def timer_loop():
    while True:
        socketio.sleep(1)
        with game_lock:
            for room in registry.all_rooms():
                if (
                    room.status == "playing"
                    and room.turn_deadline is not None
                    and time.time() > room.turn_deadline
                ):
                    room.timeout_turn()
                    broadcast_state(room)


socketio.start_background_task(timer_loop)


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True, allow_unsafe_werkzeug=True)
