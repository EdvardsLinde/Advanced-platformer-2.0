import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from game import BOARD_SIZE, GameError, Room


def make_started_room():
    room = Room(code="TEST", turn_seconds=120)
    room.add_player("red_sm", "RedSpy")
    room.add_player("red_op", "RedOp")
    room.add_player("blue_sm", "BlueSpy")
    room.add_player("blue_op", "BlueOp")
    room.set_team("red_sm", "red")
    room.set_role("red_sm", "spymaster")
    room.set_team("red_op", "red")
    room.set_role("red_op", "operative")
    room.set_team("blue_sm", "blue")
    room.set_role("blue_sm", "spymaster")
    room.set_team("blue_op", "blue")
    room.set_role("blue_op", "operative")
    room.host_sid = "red_sm"
    room.start_game("red_sm")
    return room


def test_board_has_25_unique_words_and_correct_color_counts():
    room = make_started_room()
    assert len(room.board) == BOARD_SIZE
    assert len({c.word for c in room.board}) == BOARD_SIZE
    colors = [c.color for c in room.board]
    assert colors.count("assassin") == 1
    assert colors.count("neutral") == 7
    assert colors.count("red") + colors.count("blue") == 17
    assert {colors.count("red"), colors.count("blue")} == {8, 9}


def test_can_start_requires_spymaster_and_operative_per_team():
    room = Room(code="ABCD")
    room.add_player("s1", "Solo")
    room.set_team("s1", "red")
    room.set_role("s1", "spymaster")
    assert room.can_start() is False
    with pytest.raises(GameError):
        room.start_game("s1")


def test_only_host_can_start():
    room = make_started_room()  # already started, but build a fresh one to check guard
    room2 = Room(code="XYZ")
    room2.add_player("a", "A")
    room2.add_player("b", "B")
    room2.add_player("c", "C")
    room2.add_player("d", "D")
    room2.set_team("a", "red"); room2.set_role("a", "spymaster")
    room2.set_team("b", "red"); room2.set_role("b", "operative")
    room2.set_team("c", "blue"); room2.set_role("c", "spymaster")
    room2.set_team("d", "blue"); room2.set_role("d", "operative")
    room2.host_sid = "a"
    with pytest.raises(GameError):
        room2.start_game("b")


def test_setting_second_spymaster_demotes_first():
    room = Room(code="ABCD")
    room.add_player("p1", "One")
    room.add_player("p2", "Two")
    room.set_team("p1", "red")
    room.set_role("p1", "spymaster")
    room.set_team("p2", "red")
    room.set_role("p2", "spymaster")
    assert room.players["p1"].role == "operative"
    assert room.players["p2"].role == "spymaster"


def test_give_clue_rejects_wrong_speaker_and_bad_words():
    room = make_started_room()
    turn_team = room.turn_team
    op_sid = "red_op" if turn_team == "red" else "blue_op"
    sm_sid = "red_sm" if turn_team == "red" else "blue_sm"
    other_sm = "blue_sm" if turn_team == "red" else "red_sm"

    with pytest.raises(GameError):
        room.give_clue(op_sid, "ANIMAL", 2)  # not a spymaster
    with pytest.raises(GameError):
        room.give_clue(other_sm, "ANIMAL", 2)  # wrong team's spymaster
    with pytest.raises(GameError):
        room.give_clue(sm_sid, "", 2)  # empty clue
    with pytest.raises(GameError):
        room.give_clue(sm_sid, "ANIMAL", 15)  # out of range number

    board_word = room.board[0].word
    with pytest.raises(GameError):
        room.give_clue(sm_sid, board_word, 1)  # clue equals a board word

    room.give_clue(sm_sid, "ANIMAL", 2)
    assert room.phase == "guess"
    assert room.clue["guesses_left"] == 3  # number + 1 bonus guess


def test_zero_clue_gives_unlimited_guesses():
    room = make_started_room()
    sm_sid = "red_sm" if room.turn_team == "red" else "blue_sm"
    room.give_clue(sm_sid, "EVERYTHING", 0)
    assert room.clue["unlimited"] is True
    assert room.clue["guesses_left"] == BOARD_SIZE


def test_correct_guess_continues_turn_and_wrong_guess_switches_turn():
    room = make_started_room()
    team = room.turn_team
    other = "blue" if team == "red" else "red"
    sm_sid = "red_sm" if team == "red" else "blue_sm"
    op_sid = "red_op" if team == "red" else "blue_op"

    room.give_clue(sm_sid, "CLUE", 3)
    own_index = next(i for i, c in enumerate(room.board) if c.color == team)
    room.reveal_card(op_sid, own_index)
    assert room.board[own_index].revealed is True
    assert room.turn_team == team  # correct guess: still our turn
    assert room.phase == "guess"

    other_index = next(i for i, c in enumerate(room.board) if c.color == other)
    room.reveal_card(op_sid, other_index)
    assert room.turn_team == other  # wrong guess: turn passes
    assert room.phase == "clue"


def test_assassin_ends_game_immediately():
    room = make_started_room()
    team = room.turn_team
    other = "blue" if team == "red" else "red"
    sm_sid = "red_sm" if team == "red" else "blue_sm"
    op_sid = "red_op" if team == "red" else "blue_op"

    room.give_clue(sm_sid, "CLUE", 3)
    assassin_index = next(i for i, c in enumerate(room.board) if c.color == "assassin")
    room.reveal_card(op_sid, assassin_index)

    assert room.status == "ended"
    assert room.win_reason == "assassin"
    assert room.winner == other


def test_finding_all_team_words_wins():
    room = make_started_room()
    team = room.turn_team
    sm_sid = "red_sm" if team == "red" else "blue_sm"
    op_sid = "red_op" if team == "red" else "blue_op"

    team_indices = [i for i, c in enumerate(room.board) if c.color == team]
    for idx in team_indices:
        if room.status == "ended":
            break
        if room.phase == "clue":
            room.give_clue(sm_sid, "CLUE", 9)
        room.reveal_card(op_sid, idx)

    assert room.status == "ended"
    assert room.winner == team
    assert room.win_reason == "all_found"


def test_end_turn_passes_to_other_team():
    room = make_started_room()
    team = room.turn_team
    other = "blue" if team == "red" else "red"
    sm_sid = "red_sm" if team == "red" else "blue_sm"
    op_sid = "red_op" if team == "red" else "blue_op"

    room.give_clue(sm_sid, "CLUE", 3)
    room.end_turn(op_sid)
    assert room.turn_team == other
    assert room.phase == "clue"
    assert room.clue is None


def test_timeout_turn_switches_team():
    room = make_started_room()
    team = room.turn_team
    other = "blue" if team == "red" else "red"
    room.timeout_turn()
    assert room.turn_team == other
    assert room.phase == "clue"


def test_revealing_already_revealed_card_raises():
    room = make_started_room()
    team = room.turn_team
    sm_sid = "red_sm" if team == "red" else "blue_sm"
    op_sid = "red_op" if team == "red" else "blue_op"
    room.give_clue(sm_sid, "CLUE", 3)
    idx = next(i for i, c in enumerate(room.board) if c.color == team)
    room.reveal_card(op_sid, idx)
    with pytest.raises(GameError):
        room.reveal_card(op_sid, idx)


def test_public_dict_hides_colors_from_non_spymaster_until_revealed():
    room = make_started_room()
    team = room.turn_team
    sm_sid = "red_sm" if team == "red" else "blue_sm"
    op_sid = "red_op" if team == "red" else "blue_op"

    op_view = room.public_dict(op_sid)
    assert all(c["color"] is None for c in op_view["board"])

    sm_view = room.public_dict(sm_sid)
    assert all(c["color"] is not None for c in sm_view["board"])

    room.give_clue(sm_sid, "CLUE", 3)
    idx = next(i for i, c in enumerate(room.board) if c.color == team)
    room.reveal_card(op_sid, idx)
    op_view_after = room.public_dict(op_sid)
    assert op_view_after["board"][idx]["color"] == team
