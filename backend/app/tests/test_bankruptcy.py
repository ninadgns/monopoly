from app.models.player import PlayerState
from app.engine.game import GameEngine
from app.models.game import TurnPhase


def test_bankruptcy_to_player():
    players = [
        PlayerState(player_id="p0", name="P0", token="red"),
        PlayerState(player_id="p1", name="P1", token="blue"),
    ]
    engine = GameEngine("g1", players)
    p0 = engine.get_player("p0")
    p1 = engine.get_player("p1")

    # Give p1 a property, force p0 to owe them more than p0 has
    engine.board[39]["owner_id"] = "p1"
    p1.properties.append(39)
    p0.cash = 0

    result = engine.bankruptcy_resolver.resolve("p0", "p1", 2000)
    assert result["type"] == "player"
    assert p0.is_bankrupt


def test_bankruptcy_to_bank():
    players = [
        PlayerState(player_id="p0", name="P0", token="red"),
        PlayerState(player_id="p1", name="P1", token="blue"),
    ]
    engine = GameEngine("g1", players)
    p0 = engine.get_player("p0")

    engine.board[1]["owner_id"] = "p0"
    p0.properties.append(1)

    result = engine.bankruptcy_resolver.resolve("p0", None, 2000)
    assert result["type"] == "bank"
    assert engine.board[1]["owner_id"] is None
    assert p0.is_bankrupt
