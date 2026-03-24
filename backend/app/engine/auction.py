from app.models.auction import AuctionState


class AuctionEngine:
    def __init__(self, property_position: int, eligible_players: list[str]):
        self.state = AuctionState(
            property_position=property_position,
            current_bid=0,
            current_bidder_id=None,
            active_bidders=list(eligible_players),
            passed_bidders=[],
        )

    def place_bid(self, player_id: str, amount: int) -> tuple[bool, str]:
        """Returns (success, error_message)"""
        if self.state.finished:
            return False, "Auction already finished"
        if player_id not in self.state.active_bidders:
            return False, "Player not in auction"
        if amount <= self.state.current_bid:
            return False, f"Bid must be higher than current bid of ${self.state.current_bid}"
        if amount < 1:
            return False, "Minimum bid is $1"

        self.state.current_bid = amount
        self.state.current_bidder_id = player_id
        return True, ""

    def pass_bid(self, player_id: str) -> tuple[bool, str]:
        """Player passes. Returns (finished, error)"""
        if self.state.finished:
            return False, "Auction already finished"
        if player_id not in self.state.active_bidders:
            return False, "Player not in auction"

        self.state.active_bidders.remove(player_id)
        self.state.passed_bidders.append(player_id)

        # Auction ends when ≤1 active bidder remains
        if len(self.state.active_bidders) <= 1:
            self.state.finished = True
            if self.state.current_bidder_id is not None:
                # Someone already holds the high bid — they win
                self.state.winner_id = self.state.current_bidder_id
            elif len(self.state.active_bidders) == 1:
                # No bids yet but one player remains — they win at $1
                self.state.winner_id = self.state.active_bidders[0]
                self.state.current_bid = 1
            # else: all players passed with no bids — no winner, property unsold
            return True, ""

        return False, ""

    def is_finished(self) -> bool:
        return self.state.finished

    def get_winner(self) -> tuple[str | None, int]:
        return self.state.winner_id, self.state.current_bid
