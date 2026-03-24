import pytest
from app.models.player import PlayerState
from app.engine.game import GameEngine
from app.engine.rent import RentCalculator
from app.models.game import TurnPhase


def make_engine_with_owner(position: int, owner_id: str = "p0") -> GameEngine:
    players = [
        PlayerState(player_id="p0", name="P0", token="red"),
        PlayerState(player_id="p1", name="P1", token="blue"),
    ]
    engine = GameEngine("g1", players)
    engine.board[position]["owner_id"] = owner_id
    players[0].properties.append(position)
    return engine


def test_property_rent_base():
    engine = make_engine_with_owner(1)
    calc = RentCalculator(list(engine.board.values()), engine.game_state.players)
    rent = calc.calculate_rent(1, 7, "p1")
    assert rent == 2  # Mediterranean base rent


def test_property_rent_with_monopoly():
    players = [
        PlayerState(player_id="p0", name="P0", token="red"),
        PlayerState(player_id="p1", name="P1", token="blue"),
    ]
    engine = GameEngine("g1", players)
    # Give p0 both brown properties
    engine.board[1]["owner_id"] = "p0"
    engine.board[3]["owner_id"] = "p0"
    players[0].properties = [1, 3]
    calc = RentCalculator(list(engine.board.values()), engine.game_state.players)
    rent = calc.calculate_rent(1, 7, "p1")
    assert rent == 4  # 2x base rent for monopoly


def test_railroad_rent():
    players = [
        PlayerState(player_id="p0", name="P0", token="red"),
        PlayerState(player_id="p1", name="P1", token="blue"),
    ]
    engine = GameEngine("g1", players)
    engine.board[5]["owner_id"] = "p0"
    players[0].properties = [5]
    calc = RentCalculator(list(engine.board.values()), engine.game_state.players)
    assert calc.calculate_rent(5, 7, "p1") == 25  # 1 railroad

    engine.board[15]["owner_id"] = "p0"
    players[0].properties = [5, 15]
    calc = RentCalculator(list(engine.board.values()), engine.game_state.players)
    assert calc.calculate_rent(5, 7, "p1") == 50  # 2 railroads


def test_utility_rent():
    players = [
        PlayerState(player_id="p0", name="P0", token="red"),
        PlayerState(player_id="p1", name="P1", token="blue"),
    ]
    engine = GameEngine("g1", players)
    engine.board[12]["owner_id"] = "p0"
    players[0].properties = [12]
    calc = RentCalculator(list(engine.board.values()), engine.game_state.players)
    assert calc.calculate_rent(12, 8, "p1") == 32  # 4x dice sum

    engine.board[28]["owner_id"] = "p0"
    players[0].properties = [12, 28]
    calc = RentCalculator(list(engine.board.values()), engine.game_state.players)
    assert calc.calculate_rent(12, 8, "p1") == 80  # 10x dice sum
