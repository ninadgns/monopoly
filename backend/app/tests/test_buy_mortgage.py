"""
Verify game state after buying and mortgaging properties,
with end_turn called where required to advance the turn.
"""
import pytest
from app.models.player import PlayerState
from app.engine.game import GameEngine
from app.models.game import TurnPhase


def make_engine(n: int = 2) -> GameEngine:
    players = [PlayerState(player_id=f"p{i}", name=f"Player{i}", token=f"t{i}") for i in range(n)]
    return GameEngine("g1", players)


def land_on(engine: GameEngine, player_id: str, position: int):
    """Force a player onto a position and set phase to AWAITING_BUY (unowned property)."""
    player = engine.get_player(player_id)
    player.position = position
    engine.game_state.phase = TurnPhase.AWAITING_BUY


# ---------------------------------------------------------------------------
# Buying a property
# ---------------------------------------------------------------------------

class TestBuyProperty:
    def test_cash_decreases_by_price(self):
        engine = make_engine()
        land_on(engine, "p0", 1)  # Mediterranean Ave $60
        ok, msg = engine.buy_property("p0")
        assert ok, msg
        assert engine.get_player("p0").cash == 1500 - 60

    def test_owner_set_on_board(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        assert engine.board[1]["owner_id"] == "p0"

    def test_property_in_player_list(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        assert 1 in engine.get_player("p0").properties

    def test_phase_becomes_free_action(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        assert engine.game_state.phase == TurnPhase.FREE_ACTION

    def test_board_state_synced(self):
        """game_state.board must reflect the new owner."""
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        board_space = next(s for s in engine.game_state.board if s["position"] == 1)
        assert board_space["owner_id"] == "p0"

    def test_cannot_buy_others_property(self):
        engine = make_engine()
        # p1 already owns position 3
        engine.board[3]["owner_id"] = "p1"
        engine.get_player("p1").properties.append(3)
        land_on(engine, "p0", 3)
        ok, _ = engine.buy_property("p0")
        assert not ok

    def test_cannot_buy_without_enough_cash(self):
        engine = make_engine()
        engine.get_player("p0").cash = 10  # not enough for $60
        land_on(engine, "p0", 1)
        ok, msg = engine.buy_property("p0")
        assert not ok
        assert "Insufficient" in msg

    def test_buy_railroad(self):
        engine = make_engine()
        land_on(engine, "p0", 5)  # Reading Railroad $200
        ok, msg = engine.buy_property("p0")
        assert ok, msg
        assert engine.get_player("p0").cash == 1500 - 200
        assert engine.board[5]["owner_id"] == "p0"
        assert 5 in engine.get_player("p0").properties

    def test_buy_utility(self):
        engine = make_engine()
        land_on(engine, "p0", 12)  # Electric Company $150
        ok, msg = engine.buy_property("p0")
        assert ok, msg
        assert engine.get_player("p0").cash == 1500 - 150
        assert engine.board[12]["owner_id"] == "p0"

    def test_buy_expensive_property(self):
        engine = make_engine()
        land_on(engine, "p0", 39)  # Boardwalk $400
        ok, msg = engine.buy_property("p0")
        assert ok, msg
        assert engine.get_player("p0").cash == 1500 - 400
        assert engine.board[39]["owner_id"] == "p0"

    def test_multiple_properties_accumulate(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        engine.end_turn("p0")   # p0 → FREE_ACTION → end turn → p1's turn
        # Give turn back to p0 by ending p1's turn
        engine.game_state.current_player_index = 0
        land_on(engine, "p0", 3)  # Baltic Ave $60
        engine.buy_property("p0")
        p0 = engine.get_player("p0")
        assert 1 in p0.properties
        assert 3 in p0.properties
        assert p0.cash == 1500 - 60 - 60

    def test_cannot_buy_wrong_player(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        ok, msg = engine.buy_property("p1")  # not p1's turn
        assert not ok


# ---------------------------------------------------------------------------
# End turn after buying
# ---------------------------------------------------------------------------

class TestEndTurnAfterBuy:
    def test_end_turn_advances_to_next_player(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        ok, msg = engine.end_turn("p0")
        assert ok, msg
        assert engine.game_state.current_player_index == 1

    def test_phase_resets_to_waiting_for_roll(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        engine.end_turn("p0")
        assert engine.game_state.phase == TurnPhase.WAITING_FOR_ROLL

    def test_turn_number_increments(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        engine.end_turn("p0")
        assert engine.game_state.turn_number == 1

    def test_cannot_end_turn_in_awaiting_buy(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        ok, msg = engine.end_turn("p0")
        assert not ok

    def test_wraps_around_to_first_player(self):
        engine = make_engine(2)
        # p0 buys and ends
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        engine.end_turn("p0")
        # p1's turn: set free action and end
        engine.game_state.phase = TurnPhase.FREE_ACTION
        engine.end_turn("p1")
        assert engine.game_state.current_player_index == 0


# ---------------------------------------------------------------------------
# Mortgaging a property
# ---------------------------------------------------------------------------

class TestMortgageProperty:
    def _buy_and_free(self, engine: GameEngine, position: int) -> None:
        """Helper: have p0 buy at position, then reach FREE_ACTION."""
        land_on(engine, "p0", position)
        engine.buy_property("p0")
        # already in FREE_ACTION after buy

    def test_cash_increases_by_mortgage_value(self):
        engine = make_engine()
        self._buy_and_free(engine, 1)  # Mediterranean, mortgage $30
        cash_before = engine.get_player("p0").cash
        ok, msg = engine.mortgage("p0", 1)
        assert ok, msg
        assert engine.get_player("p0").cash == cash_before + 30

    def test_board_space_marked_mortgaged(self):
        engine = make_engine()
        self._buy_and_free(engine, 1)
        engine.mortgage("p0", 1)
        assert engine.board[1]["mortgaged"] is True

    def test_board_state_synced_after_mortgage(self):
        engine = make_engine()
        self._buy_and_free(engine, 1)
        engine.mortgage("p0", 1)
        board_space = next(s for s in engine.game_state.board if s["position"] == 1)
        assert board_space["mortgaged"] is True

    def test_player_still_owns_mortgaged_property(self):
        engine = make_engine()
        self._buy_and_free(engine, 1)
        engine.mortgage("p0", 1)
        assert 1 in engine.get_player("p0").properties

    def test_cannot_mortgage_again(self):
        engine = make_engine()
        self._buy_and_free(engine, 1)
        engine.mortgage("p0", 1)
        ok, _ = engine.mortgage("p0", 1)
        assert not ok

    def test_cannot_mortgage_others_property(self):
        engine = make_engine()
        engine.board[3]["owner_id"] = "p1"
        engine.get_player("p1").properties.append(3)
        engine.game_state.phase = TurnPhase.FREE_ACTION
        ok, _ = engine.mortgage("p0", 3)
        assert not ok

    def test_cannot_mortgage_unowned_property(self):
        engine = make_engine()
        engine.game_state.phase = TurnPhase.FREE_ACTION
        ok, _ = engine.mortgage("p0", 1)
        assert not ok

    def test_cannot_mortgage_with_houses(self):
        engine = make_engine()
        # Give p0 a monopoly on brown and build a house
        engine.board[1]["owner_id"] = "p0"
        engine.board[3]["owner_id"] = "p0"
        engine.get_player("p0").properties = [1, 3]
        engine.board[1]["houses"] = 1
        engine.game_state.phase = TurnPhase.FREE_ACTION
        ok, msg = engine.mortgage("p0", 1)
        assert not ok
        assert "house" in msg.lower()

    def test_cannot_mortgage_outside_free_action(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        # phase is AWAITING_BUY here
        ok, _ = engine.mortgage("p0", 1)
        assert not ok

    def test_mortgage_railroad(self):
        engine = make_engine()
        self._buy_and_free(engine, 5)  # Reading Railroad, mortgage $100
        cash_before = engine.get_player("p0").cash
        ok, msg = engine.mortgage("p0", 5)
        assert ok, msg
        assert engine.get_player("p0").cash == cash_before + 100
        assert engine.board[5]["mortgaged"] is True


# ---------------------------------------------------------------------------
# Unmortgaging a property
# ---------------------------------------------------------------------------

class TestUnmortgageProperty:
    def _setup_mortgaged(self, engine: GameEngine, position: int) -> None:
        land_on(engine, "p0", position)
        engine.buy_property("p0")
        engine.mortgage("p0", position)

    def test_cash_decreases_by_principal_plus_10_percent(self):
        engine = make_engine()
        self._setup_mortgaged(engine, 1)  # mortgage_value=30, cost=33
        cash_before = engine.get_player("p0").cash
        ok, msg = engine.unmortgage("p0", 1)
        assert ok, msg
        assert engine.get_player("p0").cash == cash_before - 33  # 30 * 1.1 = 33

    def test_board_space_unmarked(self):
        engine = make_engine()
        self._setup_mortgaged(engine, 1)
        engine.unmortgage("p0", 1)
        assert engine.board[1]["mortgaged"] is False

    def test_board_state_synced_after_unmortgage(self):
        engine = make_engine()
        self._setup_mortgaged(engine, 1)
        engine.unmortgage("p0", 1)
        board_space = next(s for s in engine.game_state.board if s["position"] == 1)
        assert board_space["mortgaged"] is False

    def test_cannot_unmortgage_unowned(self):
        engine = make_engine()
        engine.game_state.phase = TurnPhase.FREE_ACTION
        ok, _ = engine.unmortgage("p0", 1)
        assert not ok

    def test_cannot_unmortgage_if_not_mortgaged(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        ok, _ = engine.unmortgage("p0", 1)
        assert not ok

    def test_cannot_unmortgage_without_enough_cash(self):
        engine = make_engine()
        self._setup_mortgaged(engine, 1)
        engine.get_player("p0").cash = 5  # not enough for $33
        ok, msg = engine.unmortgage("p0", 1)
        assert not ok
        assert "Need" in msg or "insufficient" in msg.lower()

    def test_unmortgage_railroad(self):
        engine = make_engine()
        land_on(engine, "p0", 5)   # Reading Railroad $200, mortgage $100
        engine.buy_property("p0")
        engine.mortgage("p0", 5)
        cash_before = engine.get_player("p0").cash
        ok, msg = engine.unmortgage("p0", 5)
        assert ok, msg
        assert engine.get_player("p0").cash == cash_before - 110  # 100 * 1.1


# ---------------------------------------------------------------------------
# End turn after mortgaging
# ---------------------------------------------------------------------------

class TestEndTurnAfterMortgage:
    def test_end_turn_after_mortgage_advances_player(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        engine.mortgage("p0", 1)
        ok, msg = engine.end_turn("p0")
        assert ok, msg
        assert engine.game_state.current_player_index == 1
        assert engine.game_state.phase == TurnPhase.WAITING_FOR_ROLL

    def test_mortgage_state_persists_after_end_turn(self):
        engine = make_engine()
        land_on(engine, "p0", 1)
        engine.buy_property("p0")
        engine.mortgage("p0", 1)
        engine.end_turn("p0")
        # p1's turn now, but p0's property is still mortgaged
        assert engine.board[1]["mortgaged"] is True
        assert 1 in engine.get_player("p0").properties
