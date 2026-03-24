from app.engine.auction import AuctionEngine


def test_auction_basic():
    engine = AuctionEngine(1, ["p0", "p1", "p2"])
    success, _ = engine.place_bid("p0", 100)
    assert success
    assert engine.state.current_bid == 100

    finished, _ = engine.pass_bid("p1")
    assert not finished

    finished, _ = engine.pass_bid("p2")
    assert finished
    assert engine.state.winner_id == "p0"


def test_auction_higher_bid_required():
    engine = AuctionEngine(1, ["p0", "p1"])
    engine.place_bid("p0", 50)
    success, msg = engine.place_bid("p1", 50)
    assert not success
    assert "higher" in msg.lower()


def test_auction_all_pass_3_players():
    """With 3 players, p0 and p1 pass with no bids: p2 wins at $1.
    The auction ends the moment p1 passes (only p2 remains), so p2 never
    gets to pass — they auto-win as the last active bidder."""
    engine = AuctionEngine(1, ["p0", "p1", "p2"])
    finished, _ = engine.pass_bid("p0")
    assert not finished               # two still active
    finished, _ = engine.pass_bid("p1")
    assert finished                   # only p2 remains → auto-wins
    assert engine.state.winner_id == "p2"
    assert engine.state.current_bid == 1
    # Attempting to pass as p2 now fails — auction already closed
    ok, err = engine.pass_bid("p2")
    assert not ok
    assert "finished" in err.lower()


# --- Early-pass scenarios (the bug case) ---

def test_first_player_passes_before_any_bid_2_players():
    """p0 passes with no bids: p1 should win at $1, not get nothing."""
    engine = AuctionEngine(1, ["p0", "p1"])
    finished, err = engine.pass_bid("p0")
    assert not err
    assert finished
    assert engine.state.winner_id == "p1"
    assert engine.state.current_bid == 1


def test_first_player_passes_before_any_bid_3_players():
    """p0 passes early in a 3-player auction — auction continues, not won by no-one."""
    engine = AuctionEngine(1, ["p0", "p1", "p2"])
    finished, _ = engine.pass_bid("p0")
    assert not finished  # two active bidders remain, not over yet
    assert engine.state.winner_id is None


def test_two_pass_before_bid_last_wins_at_1():
    """In a 3-player auction, two pass with no bids: last player wins at $1."""
    engine = AuctionEngine(1, ["p0", "p1", "p2"])
    engine.pass_bid("p0")
    finished, _ = engine.pass_bid("p1")
    assert finished
    assert engine.state.winner_id == "p2"
    assert engine.state.current_bid == 1


def test_pass_after_bid_gives_win_to_bidder():
    """High bidder's win is not disturbed when remaining player passes."""
    engine = AuctionEngine(1, ["p0", "p1", "p2"])
    engine.place_bid("p1", 80)
    engine.pass_bid("p0")          # p0 out, p1 still high bidder
    finished, _ = engine.pass_bid("p2")   # p2 out → only p1 remains
    assert finished
    assert engine.state.winner_id == "p1"
    assert engine.state.current_bid == 80


def test_non_bidder_passes_last_giving_win_to_prior_bidder():
    """p0 bids, p1 passes: p0 still wins (p1 never bid)."""
    engine = AuctionEngine(1, ["p0", "p1"])
    engine.place_bid("p0", 50)
    finished, _ = engine.pass_bid("p1")
    assert finished
    assert engine.state.winner_id == "p0"
    assert engine.state.current_bid == 50


def test_winner_at_1_not_zero_when_no_bids():
    """Winning bid when no one bid must be $1, never $0."""
    engine = AuctionEngine(1, ["p0", "p1"])
    engine.pass_bid("p0")
    assert engine.state.current_bid == 1
