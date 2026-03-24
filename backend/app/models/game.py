from enum import Enum
from pydantic import BaseModel, Field
from .player import PlayerState
from .board import Space, Property, Railroad, Utility
from .auction import AuctionState


class TurnPhase(str, Enum):
    WAITING_FOR_ROLL = "WAITING_FOR_ROLL"
    IN_JAIL_DECISION = "IN_JAIL_DECISION"
    ROLLED = "ROLLED"
    AWAITING_BUY = "AWAITING_BUY"
    CARD_DRAWN = "CARD_DRAWN"
    FREE_ACTION = "FREE_ACTION"
    AUCTION_RUNNING = "AUCTION_RUNNING"
    TRADE_PENDING = "TRADE_PENDING"
    GAME_OVER = "GAME_OVER"


class TradeOffer(BaseModel):
    trade_id: str
    proposer_id: str
    target_id: str
    offer_cash: int = 0
    offer_properties: list[int] = Field(default_factory=list)  # positions
    request_cash: int = 0
    request_properties: list[int] = Field(default_factory=list)
    status: str = "pending"  # pending, accepted, rejected


class GameState(BaseModel):
    game_id: str
    players: list[PlayerState]
    board: list[dict]  # serialized spaces
    current_player_index: int = 0
    phase: TurnPhase = TurnPhase.WAITING_FOR_ROLL
    dice: tuple[int, int] = (0, 0)
    doubles_streak: int = 0
    houses_in_bank: int = 32
    hotels_in_bank: int = 12
    free_parking_pot: int = 0
    auction: AuctionState | None = None
    pending_trade: TradeOffer | None = None
    last_card: dict | None = None
    turn_number: int = 0
    winner_id: str | None = None

    @property
    def current_player(self) -> PlayerState:
        return self.players[self.current_player_index]


class RoomPhase(str, Enum):
    LOBBY = "lobby"
    PLAYING = "playing"
    FINISHED = "finished"


class RoomState(BaseModel):
    room_id: str
    room_name: str
    host_id: str
    players: list[PlayerState] = Field(default_factory=list)
    phase: RoomPhase = RoomPhase.LOBBY
    game: GameState | None = None
    max_players: int = 6
