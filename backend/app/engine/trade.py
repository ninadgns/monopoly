import uuid
from app.models.game import TradeOffer


class TradeNegotiation:
    def __init__(self, game_engine):
        self.engine = game_engine

    def propose(self, proposer_id: str, target_id: str, offer_cash: int,
                offer_properties: list[int], request_cash: int,
                request_properties: list[int]) -> tuple[TradeOffer | None, str]:
        # Validate proposer owns offered properties
        proposer = self.engine.get_player(proposer_id)
        for pos in offer_properties:
            if pos not in proposer.properties:
                return None, f"You don't own property at position {pos}"

        # Validate target owns requested properties
        target = self.engine.get_player(target_id)
        for pos in request_properties:
            if pos not in target.properties:
                return None, f"Target doesn't own property at position {pos}"

        if offer_cash > proposer.cash:
            return None, "Insufficient cash for this offer"

        trade = TradeOffer(
            trade_id=str(uuid.uuid4()),
            proposer_id=proposer_id,
            target_id=target_id,
            offer_cash=offer_cash,
            offer_properties=offer_properties,
            request_cash=request_cash,
            request_properties=request_properties,
        )
        return trade, ""

    def execute(self, trade: TradeOffer) -> tuple[bool, str]:
        """Execute an accepted trade."""
        proposer = self.engine.get_player(trade.proposer_id)
        target = self.engine.get_player(trade.target_id)

        # Validate still valid
        if trade.offer_cash > proposer.cash:
            return False, "Proposer no longer has enough cash"
        if trade.request_cash > target.cash:
            return False, "Target no longer has enough cash"

        # Transfer cash
        proposer.cash -= trade.offer_cash
        target.cash += trade.offer_cash
        target.cash -= trade.request_cash
        proposer.cash += trade.request_cash

        # Transfer properties
        for pos in trade.offer_properties:
            self.engine.board[pos]["owner_id"] = trade.target_id
            proposer.properties.remove(pos)
            target.properties.append(pos)
            # Handle mortgaged property transfer: 10% fee
            if self.engine.board[pos].get("mortgaged"):
                fee = int(self.engine.board[pos]["mortgage_value"] * 0.1)
                target.cash -= fee

        for pos in trade.request_properties:
            self.engine.board[pos]["owner_id"] = trade.proposer_id
            target.properties.remove(pos)
            proposer.properties.append(pos)
            if self.engine.board[pos].get("mortgaged"):
                fee = int(self.engine.board[pos]["mortgage_value"] * 0.1)
                proposer.cash -= fee

        return True, ""
