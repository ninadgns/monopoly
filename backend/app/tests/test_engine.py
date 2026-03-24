import pytest
from app.models.player import PlayerState
from app.engine.game import GameEngine
from app.models.game import TurnPhase


def make_players(n: int = 2) -> list[PlayerState]:
    return [
        PlayerState(player_id=f"p{i}", name=f"Player{i}", token=f"token{i}")
        for i in range(n)
    ]


def test_initial_state():
    players = make_players(2)
    engine = GameEngine("game1", players)
    gs = engine.game_state
    assert gs.phase == TurnPhase.WAITING_FOR_ROLL
    assert len(gs.players) == 2
    assert gs.players[0].cash == 1500
    assert gs.houses_in_bank == 32
    assert gs.hotels_in_bank == 12


def test_roll_dice():
    players = make_players(2)
    engine = GameEngine("game1", players)
    success, msg = engine.roll_dice("p0")
    assert success, msg
    gs = engine.game_state
    assert gs.dice[0] in range(1, 7)
    assert gs.dice[1] in range(1, 7)


def test_buy_property():
    players = make_players(2)
    engine = GameEngine("game1", players)
    # Force position to a property
    player = engine.get_player("p0")
    player.position = 1  # Mediterranean Ave
    engine.game_state.phase = TurnPhase.AWAITING_BUY
    success, msg = engine.buy_property("p0")
    assert success, msg
    assert player.cash == 1500 - 60
    assert engine.board[1]["owner_id"] == "p0"


def test_end_turn_advances_player():
    players = make_players(2)
    engine = GameEngine("game1", players)
    engine.game_state.phase = TurnPhase.FREE_ACTION
    success, msg = engine.end_turn("p0")
    assert success
    assert engine.game_state.current_player_index == 1


def test_jail_send_and_receive():
    players = make_players(2)
    engine = GameEngine("game1", players)
    player = engine.get_player("p0")
    engine._send_to_jail(player)
    assert player.in_jail
    assert player.position == 10
    assert player.jail_turns == 3
