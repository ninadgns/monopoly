from typing import Literal, Union, Annotated
from pydantic import BaseModel, Field
from .game import GameState, TradeOffer, TurnPhase
from .auction import AuctionState


# ---- Client → Server Messages ----

class JoinRoomMessage(BaseModel):
    action: Literal["join_room"]
    player_name: str
    token: str


class StartGameMessage(BaseModel):
    action: Literal["start_game"]


class RollDiceMessage(BaseModel):
    action: Literal["roll_dice"]


class JailDecisionMessage(BaseModel):
    action: Literal["jail_decision"]
    choice: Literal["pay_fine", "use_card", "roll"]


class BuyPropertyMessage(BaseModel):
    action: Literal["buy_property"]


class DeclinePropertyMessage(BaseModel):
    action: Literal["decline_property"]


class IncomeTaxChoiceMessage(BaseModel):
    action: Literal["income_tax_choice"]
    choice: Literal["flat", "percent"]


class BuildHouseMessage(BaseModel):
    action: Literal["build_house"]
    position: int
    quantity: int = 1


class SellHouseMessage(BaseModel):
    action: Literal["sell_house"]
    position: int
    quantity: int = 1


class MortgageMessage(BaseModel):
    action: Literal["mortgage"]
    position: int


class UnmortgageMessage(BaseModel):
    action: Literal["unmortgage"]
    position: int


class AuctionBidMessage(BaseModel):
    action: Literal["auction_bid"]
    amount: int


class AuctionPassMessage(BaseModel):
    action: Literal["auction_pass"]


class ProposeTradeMessage(BaseModel):
    action: Literal["propose_trade"]
    target_player_id: str
    offer_cash: int = 0
    offer_properties: list[int] = []
    request_cash: int = 0
    request_properties: list[int] = []


class AcceptTradeMessage(BaseModel):
    action: Literal["accept_trade"]
    trade_id: str


class RejectTradeMessage(BaseModel):
    action: Literal["reject_trade"]
    trade_id: str


class CounterTradeMessage(BaseModel):
    action: Literal["counter_trade"]
    trade_id: str
    offer_cash: int = 0
    offer_properties: list[int] = []
    request_cash: int = 0
    request_properties: list[int] = []


class EndTurnMessage(BaseModel):
    action: Literal["end_turn"]


ClientMessage = Annotated[
    Union[
        JoinRoomMessage, StartGameMessage, RollDiceMessage, JailDecisionMessage,
        BuyPropertyMessage, DeclinePropertyMessage, IncomeTaxChoiceMessage,
        BuildHouseMessage, SellHouseMessage, MortgageMessage, UnmortgageMessage,
        AuctionBidMessage, AuctionPassMessage, ProposeTradeMessage,
        AcceptTradeMessage, RejectTradeMessage, CounterTradeMessage, EndTurnMessage,
    ],
    Field(discriminator="action")
]


# ---- Server → Client Messages ----

class RoomJoinedEvent(BaseModel):
    event: Literal["room_joined"] = "room_joined"
    player_id: str
    room: dict


class GameStartedEvent(BaseModel):
    event: Literal["game_started"] = "game_started"
    state: GameState


class StateSyncEvent(BaseModel):
    event: Literal["state_sync"] = "state_sync"
    state: GameState


class DiceRolledEvent(BaseModel):
    event: Literal["dice_rolled"] = "dice_rolled"
    player_id: str
    die1: int
    die2: int
    is_doubles: bool
    doubles_streak: int


class PlayerMovedEvent(BaseModel):
    event: Literal["player_moved"] = "player_moved"
    player_id: str
    from_pos: int
    to_pos: int
    passed_go: bool


class PhaseChangedEvent(BaseModel):
    event: Literal["phase_changed"] = "phase_changed"
    phase: TurnPhase
    current_player_id: str


class CardDrawnEvent(BaseModel):
    event: Literal["card_drawn"] = "card_drawn"
    deck: str
    card_text: str
    effect: dict


class AuctionUpdatedEvent(BaseModel):
    event: Literal["auction_updated"] = "auction_updated"
    auction: AuctionState


class TradeProposedEvent(BaseModel):
    event: Literal["trade_proposed"] = "trade_proposed"
    trade: TradeOffer


class PlayerBankruptEvent(BaseModel):
    event: Literal["player_bankrupt"] = "player_bankrupt"
    player_id: str
    creditor_id: str | None


class GameOverEvent(BaseModel):
    event: Literal["game_over"] = "game_over"
    winner_id: str
    final_scores: dict


class ErrorEvent(BaseModel):
    event: Literal["error"] = "error"
    code: str
    message: str


class PlayerJoinedEvent(BaseModel):
    event: Literal["player_joined"] = "player_joined"
    player: dict


class PlayerLeftEvent(BaseModel):
    event: Literal["player_left"] = "player_left"
    player_id: str
