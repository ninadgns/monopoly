from app.models.board import SpaceType


class BankruptcyResolver:
    def __init__(self, game_engine):
        self.engine = game_engine

    def resolve(self, debtor_id: str, creditor_id: str | None, debt: int) -> dict:
        """
        Handle bankruptcy.
        - debt to another player: all assets transfer to creditor
        - debt to bank: all properties go to auction, cash to bank
        Returns {"type": "player"|"bank", "assets_transferred": [...]}
        """
        debtor = self.engine.get_player(debtor_id)
        debtor.is_bankrupt = True

        # Return get out of jail free cards
        if debtor.get_out_of_jail_cards > 0:
            # Return to appropriate decks
            debtor.get_out_of_jail_cards = 0

        if creditor_id:
            return self._resolve_to_player(debtor, creditor_id)
        else:
            return self._resolve_to_bank(debtor)

    def _resolve_to_player(self, debtor, creditor_id: str) -> dict:
        creditor = self.engine.get_player(creditor_id)

        # Transfer all cash
        creditor.cash += debtor.cash
        debtor.cash = 0

        # Transfer all properties (with their mortgage state)
        transferred = []
        for pos in list(debtor.properties):
            space = self.engine.board[pos]
            old_owner = space.get("owner_id")
            space["owner_id"] = creditor_id
            creditor.properties.append(pos)

            # If mortgaged, creditor can pay 10% to lift it now or must pay 10% when unmortgaging
            if space.get("mortgaged"):
                # 10% fee immediately
                fee = int(space["mortgage_value"] * 0.1)
                creditor.cash -= fee
                transferred.append({"position": pos, "mortgaged": True, "fee_paid": fee})
            else:
                transferred.append({"position": pos, "mortgaged": False})

        debtor.properties.clear()

        return {"type": "player", "creditor_id": creditor_id, "assets_transferred": transferred}

    def _resolve_to_bank(self, debtor) -> dict:
        """All properties get queued for auction."""
        auctioned = []
        for pos in list(debtor.properties):
            space = self.engine.board[pos]
            space["owner_id"] = None
            space["mortgaged"] = False
            space["houses"] = 0
            auctioned.append(pos)

        debtor.properties.clear()

        # Return houses/hotels to bank
        # (already reset above)

        return {"type": "bank", "positions_to_auction": auctioned}
