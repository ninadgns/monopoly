from pydantic import BaseModel


class AuctionState(BaseModel):
    property_position: int
    current_bid: int = 0
    current_bidder_id: str | None = None
    active_bidders: list[str] = []
    passed_bidders: list[str] = []
    round: int = 0
    finished: bool = False
    winner_id: str | None = None
