import random
import uuid
from typing import Callable
from app.models.game import GameState, TurnPhase, TradeOffer
from app.models.player import PlayerState
from app.models.board import SpaceType
from app.models.auction import AuctionState
from app.engine.board import BOARD_SPACES
from app.engine.cards import CardDeck, CHANCE_CARDS, COMMUNITY_CHEST_CARDS
from app.engine.rent import RentCalculator
from app.engine.auction import AuctionEngine
from app.engine.bankruptcy import BankruptcyResolver
from app.engine.trade import TradeNegotiation
from app.engine.actions import PropertyActions


class GameEngine:
    def __init__(self, game_id: str, players: list[PlayerState]):
        self.game_id = game_id
        self.players_list = players
        self.board: dict[int, dict] = {s["position"]: dict(s) for s in BOARD_SPACES}
        self.chance_deck = CardDeck(CHANCE_CARDS)
        self.cc_deck = CardDeck(COMMUNITY_CHEST_CARDS)
        self._auction_engine: AuctionEngine | None = None
        self._pending_trade: TradeOffer | None = None

        self.game_state = GameState(
            game_id=game_id,
            players=players,
            board=list(self.board.values()),
            phase=TurnPhase.WAITING_FOR_ROLL,
            houses_in_bank=32,
            hotels_in_bank=12,
        )

        # Sub-engines
        self.property_actions = PropertyActions(self)
        self.bankruptcy_resolver = BankruptcyResolver(self)
        self.trade_negotiation = TradeNegotiation(self)

        # Event callbacks
        self._event_handlers: list[Callable] = []

    def add_event_handler(self, handler: Callable):
        self._event_handlers.append(handler)

    def emit(self, event: dict):
        for handler in self._event_handlers:
            handler(event)

    def get_player(self, player_id: str) -> PlayerState | None:
        for p in self.game_state.players:
            if p.player_id == player_id:
                return p
        return None

    def get_current_player(self) -> PlayerState:
        return self.game_state.players[self.game_state.current_player_index]

    def _sync_board_to_state(self):
        self.game_state.board = list(self.board.values())

    # ---- Actions ----

    def roll_dice(self, player_id: str) -> tuple[bool, str]:
        gs = self.game_state
        player = self.get_player(player_id)
        if not player:
            return False, "Player not found"
        if player_id != self.get_current_player().player_id:
            return False, "Not your turn"
        if gs.phase not in (TurnPhase.WAITING_FOR_ROLL, TurnPhase.IN_JAIL_DECISION):
            return False, f"Cannot roll in phase {gs.phase}"

        die1 = random.randint(1, 6)
        die2 = random.randint(1, 6)
        is_doubles = die1 == die2
        gs.dice = (die1, die2)
        dice_sum = die1 + die2

        self.emit({"event": "dice_rolled", "player_id": player_id,
                   "die1": die1, "die2": die2, "is_doubles": is_doubles,
                   "doubles_streak": gs.doubles_streak})

        if player.in_jail:
            return self._handle_jail_roll(player, die1, die2, is_doubles)

        if is_doubles:
            gs.doubles_streak += 1
            if gs.doubles_streak >= 3:
                # Go to jail on 3rd double
                gs.doubles_streak = 0
                return self._send_to_jail(player)
        else:
            gs.doubles_streak = 0

        return self._move_player(player, dice_sum)

    def jail_decision(self, player_id: str, choice: str) -> tuple[bool, str]:
        player = self.get_player(player_id)
        gs = self.game_state
        if not player or not player.in_jail:
            return False, "Player not in jail"
        if player_id != self.get_current_player().player_id:
            return False, "Not your turn"

        if choice == "pay_fine":
            if player.cash < 50:
                return False, "Not enough cash to pay $50 fine"
            player.cash -= 50
            player.in_jail = False
            player.jail_turns = 0
            gs.phase = TurnPhase.WAITING_FOR_ROLL
            return True, ""

        elif choice == "use_card":
            if player.get_out_of_jail_cards < 1:
                return False, "No Get Out of Jail Free card"
            player.get_out_of_jail_cards -= 1
            player.in_jail = False
            player.jail_turns = 0
            gs.phase = TurnPhase.WAITING_FOR_ROLL
            return True, ""

        elif choice == "roll":
            # Roll for doubles; handled in roll_dice
            gs.phase = TurnPhase.WAITING_FOR_ROLL
            return True, ""

        return False, "Unknown choice"

    def _handle_jail_roll(self, player: PlayerState, die1: int, die2: int,
                          is_doubles: bool) -> tuple[bool, str]:
        gs = self.game_state
        if is_doubles:
            player.in_jail = False
            player.jail_turns = 0
            gs.doubles_streak = 0  # Don't get another turn for doubles out of jail
            return self._move_player(player, die1 + die2)
        else:
            player.jail_turns -= 1
            if player.jail_turns <= 0:
                # Must pay fine after 3 failed attempts
                player.cash -= 50
                player.in_jail = False
                player.jail_turns = 0
                return self._move_player(player, die1 + die2)
            else:
                gs.phase = TurnPhase.FREE_ACTION
                self._sync_board_to_state()
                return True, ""

    def _send_to_jail(self, player: PlayerState) -> tuple[bool, str]:
        old_pos = player.position
        player.position = 10
        player.in_jail = True
        player.jail_turns = 3
        self.game_state.phase = TurnPhase.FREE_ACTION
        self.emit({"event": "player_moved", "player_id": player.player_id,
                   "from_pos": old_pos, "to_pos": 10, "passed_go": False})
        self.emit({"event": "sent_to_jail", "player_id": player.player_id})
        self._sync_board_to_state()
        return True, ""

    def _move_player(self, player: PlayerState, steps: int) -> tuple[bool, str]:
        gs = self.game_state
        old_pos = player.position
        new_pos = (old_pos + steps) % 40
        passed_go = new_pos < old_pos

        if passed_go:
            player.cash += 200

        player.position = new_pos
        self.emit({"event": "player_moved", "player_id": player.player_id,
                   "from_pos": old_pos, "to_pos": new_pos, "passed_go": passed_go})

        return self._handle_landing(player, new_pos)

    def _handle_landing(self, player: PlayerState, position: int) -> tuple[bool, str]:
        gs = self.game_state
        space = self.board[position]
        space_type = space.get("type")

        if space_type == SpaceType.GO:
            gs.phase = TurnPhase.FREE_ACTION

        elif space_type == SpaceType.JAIL:
            # Just visiting
            gs.phase = TurnPhase.FREE_ACTION

        elif space_type == SpaceType.GO_TO_JAIL:
            self._send_to_jail(player)
            return True, ""

        elif space_type == SpaceType.FREE_PARKING:
            gs.phase = TurnPhase.FREE_ACTION

        elif space_type == SpaceType.TAX:
            self._handle_tax(player, space)
            gs.phase = TurnPhase.FREE_ACTION

        elif space_type == SpaceType.CHANCE:
            card = self.chance_deck.draw()
            gs.last_card = {"deck": "chance", "text": card.text, "effect": card.effect}
            self.emit({"event": "card_drawn", "deck": "chance",
                       "card_text": card.text, "effect": card.effect,
                       "player_id": player.player_id, "player_name": player.name})
            result = self._apply_card(player, card)
            if not result:
                gs.phase = TurnPhase.FREE_ACTION

        elif space_type == SpaceType.COMMUNITY_CHEST:
            card = self.cc_deck.draw()
            gs.last_card = {"deck": "community_chest", "text": card.text, "effect": card.effect}
            self.emit({"event": "card_drawn", "deck": "community_chest",
                       "card_text": card.text, "effect": card.effect,
                       "player_id": player.player_id, "player_name": player.name})
            result = self._apply_card(player, card)
            if not result:
                gs.phase = TurnPhase.FREE_ACTION

        elif space_type in (SpaceType.PROPERTY, SpaceType.RAILROAD, SpaceType.UTILITY):
            owner_id = space.get("owner_id")
            if not owner_id:
                # Offer to buy
                gs.phase = TurnPhase.AWAITING_BUY
            elif owner_id == player.player_id:
                gs.phase = TurnPhase.FREE_ACTION
            elif not space.get("mortgaged"):
                # Pay rent
                rent_calc = RentCalculator(list(self.board.values()), gs.players)
                rent = rent_calc.calculate_rent(position, sum(gs.dice), player.player_id)
                if rent > 0:
                    self._collect_rent(player, owner_id, rent)
                gs.phase = TurnPhase.FREE_ACTION

        self._sync_board_to_state()
        self.emit({"event": "phase_changed", "phase": gs.phase,
                   "current_player_id": self.get_current_player().player_id})
        return True, ""

    def _handle_tax(self, player: PlayerState, space: dict):
        if space["position"] == 4:  # Income Tax - player will choose
            self.game_state.phase = TurnPhase.ROLLED  # Wait for choice
        else:
            amount = space.get("amount", 100)
            player.cash -= amount
            self.emit({"event": "tax_paid", "player_id": player.player_id,
                       "amount": amount, "tax_type": "luxury"})

    def income_tax_choice(self, player_id: str, choice: str) -> tuple[bool, str]:
        player = self.get_player(player_id)
        if not player:
            return False, "Player not found"
        if player_id != self.get_current_player().player_id:
            return False, "Not your turn"

        if choice == "flat":
            amount = 200
            player.cash -= amount
        elif choice == "percent":
            # 10% of total assets (simplified: cash + property values)
            assets = self._calculate_total_assets(player)
            amount = int(assets * 0.1)
            player.cash -= amount
        else:
            return False, "Unknown choice"

        self.emit({"event": "tax_paid", "player_id": player_id,
                   "amount": amount, "tax_type": "income"})
        self.game_state.phase = TurnPhase.FREE_ACTION
        self._sync_board_to_state()
        self.emit({"event": "phase_changed", "phase": TurnPhase.FREE_ACTION,
                   "current_player_id": player_id})
        return True, ""

    def _calculate_total_assets(self, player: PlayerState) -> int:
        total = player.cash
        for pos in player.properties:
            space = self.board[pos]
            if not space.get("mortgaged"):
                total += space.get("price", 0)
                total += space.get("houses", 0) * space.get("house_cost", 0)
        return total

    def _apply_card(self, player: PlayerState, card) -> bool:
        """Apply card effect. Returns True if phase will be set by sub-action."""
        effect = card.effect
        effect_type = effect.get("type")
        gs = self.game_state

        if effect_type == "move_to":
            target = effect["target"]
            old_pos = player.position
            passed_go = target < old_pos and effect.get("collect_go", True)
            if passed_go:
                player.cash += 200
            player.position = target
            self.emit({"event": "player_moved", "player_id": player.player_id,
                       "from_pos": old_pos, "to_pos": target, "passed_go": passed_go})
            self._handle_landing(player, target)
            return True

        elif effect_type == "move_relative":
            steps = effect["amount"]
            new_pos = (player.position + steps) % 40
            old_pos = player.position
            player.position = new_pos
            self.emit({"event": "player_moved", "player_id": player.player_id,
                       "from_pos": old_pos, "to_pos": new_pos, "passed_go": False})
            self._handle_landing(player, new_pos)
            return True

        elif effect_type == "cash":
            player.cash += effect["amount"]

        elif effect_type == "get_out_of_jail":
            player.get_out_of_jail_cards += 1

        elif effect_type == "go_to_jail":
            self._send_to_jail(player)
            return True

        elif effect_type == "repairs":
            total = 0
            for pos in player.properties:
                h = self.board[pos].get("houses", 0)
                if h == 5:
                    total += effect.get("hotel_cost", 100)
                else:
                    total += h * effect.get("house_cost", 25)
            player.cash -= total

        elif effect_type == "pay_each_player":
            amount = effect["amount"]
            for p in gs.players:
                if p.player_id != player.player_id and not p.is_bankrupt:
                    player.cash -= amount
                    p.cash += amount

        elif effect_type == "collect_from_each_player":
            amount = effect["amount"]
            for p in gs.players:
                if p.player_id != player.player_id and not p.is_bankrupt:
                    player.cash += amount
                    p.cash -= amount

        elif effect_type == "nearest_railroad":
            railroad_positions = [5, 15, 25, 35]
            current = player.position
            nearest = min(railroad_positions, key=lambda p: (p - current) % 40)
            old_pos = current
            passed_go = nearest < current
            if passed_go:
                player.cash += 200
            player.position = nearest
            self.emit({"event": "player_moved", "player_id": player.player_id,
                       "from_pos": old_pos, "to_pos": nearest, "passed_go": passed_go})
            space = self.board[nearest]
            if space.get("owner_id") and space.get("owner_id") != player.player_id:
                rent_calc = RentCalculator(list(self.board.values()), gs.players)
                rent = rent_calc.calculate_rent(nearest, sum(gs.dice), player.player_id) * 2
                self._collect_rent(player, space["owner_id"], rent)
            elif not space.get("owner_id"):
                gs.phase = TurnPhase.AWAITING_BUY
                self._sync_board_to_state()
                return True

        elif effect_type == "nearest_utility":
            utility_positions = [12, 28]
            current = player.position
            nearest = min(utility_positions, key=lambda p: (p - current) % 40)
            old_pos = current
            passed_go = nearest < current
            if passed_go:
                player.cash += 200
            player.position = nearest
            self.emit({"event": "player_moved", "player_id": player.player_id,
                       "from_pos": old_pos, "to_pos": nearest, "passed_go": passed_go})
            space = self.board[nearest]
            if space.get("owner_id") and space.get("owner_id") != player.player_id:
                rent = 10 * sum(gs.dice)  # 10x dice for nearest utility card
                self._collect_rent(player, space["owner_id"], rent)
            elif not space.get("owner_id"):
                gs.phase = TurnPhase.AWAITING_BUY
                self._sync_board_to_state()
                return True

        return False

    def _collect_rent(self, payer: PlayerState, owner_id: str, amount: int):
        owner = self.get_player(owner_id)
        if not owner:
            return
        actual = min(amount, payer.cash)  # Can't pay more than you have
        payer.cash -= actual
        owner.cash += actual
        self.emit({"event": "rent_collected", "payer_id": payer.player_id,
                   "owner_id": owner_id, "amount": actual,
                   "position": payer.position})
        if payer.cash <= 0:
            self._check_bankruptcy(payer, owner_id, amount - actual)

    def _check_bankruptcy(self, player: PlayerState, creditor_id: str, remaining_debt: int):
        # Check if player can raise cash through selling/mortgaging
        # For now, trigger bankruptcy if cash goes negative
        if player.cash < 0:
            result = self.bankruptcy_resolver.resolve(player.player_id, creditor_id, abs(player.cash))
            player.cash = 0
            self.emit({"event": "player_bankrupt", "player_id": player.player_id,
                       "creditor_id": creditor_id})
            self._check_game_over()

    def _check_game_over(self):
        active = [p for p in self.game_state.players if not p.is_bankrupt]
        if len(active) == 1:
            winner = active[0]
            self.game_state.phase = TurnPhase.GAME_OVER
            self.game_state.winner_id = winner.player_id
            scores = {p.player_id: self._calculate_total_assets(p)
                      for p in self.game_state.players}
            self.emit({"event": "game_over", "winner_id": winner.player_id,
                       "final_scores": scores})

    # ---- Buy/Auction ----

    def buy_property(self, player_id: str) -> tuple[bool, str]:
        gs = self.game_state
        player = self.get_player(player_id)
        if player_id != self.get_current_player().player_id:
            return False, "Not your turn"
        if gs.phase != TurnPhase.AWAITING_BUY:
            return False, "Not in buy phase"

        position = player.position
        price = self.board[position].get("price", 0)
        success, msg = self.property_actions.buy_property(player_id, position)
        if success:
            self.emit({"event": "property_purchased", "player_id": player_id,
                       "position": position, "price": price})
            gs.phase = TurnPhase.FREE_ACTION
            self._sync_board_to_state()
            self.emit({"event": "phase_changed", "phase": TurnPhase.FREE_ACTION,
                       "current_player_id": player_id})
        return success, msg

    def decline_property(self, player_id: str) -> tuple[bool, str]:
        gs = self.game_state
        player = self.get_player(player_id)
        if player_id != self.get_current_player().player_id:
            return False, "Not your turn"
        if gs.phase != TurnPhase.AWAITING_BUY:
            return False, "Not in buy phase"

        # Start auction
        active_players = [p.player_id for p in gs.players if not p.is_bankrupt]
        self._auction_engine = AuctionEngine(player.position, active_players)
        gs.auction = self._auction_engine.state
        gs.phase = TurnPhase.AUCTION_RUNNING
        self._sync_board_to_state()
        self.emit({"event": "auction_updated", "auction": gs.auction.model_dump()})
        self.emit({"event": "phase_changed", "phase": TurnPhase.AUCTION_RUNNING,
                   "current_player_id": player_id})
        return True, ""

    def auction_bid(self, player_id: str, amount: int) -> tuple[bool, str]:
        gs = self.game_state
        if gs.phase != TurnPhase.AUCTION_RUNNING or not self._auction_engine:
            return False, "No auction in progress"

        success, msg = self._auction_engine.place_bid(player_id, amount)
        if success:
            gs.auction = self._auction_engine.state
            self._sync_board_to_state()
            self.emit({"event": "auction_updated", "auction": gs.auction.model_dump()})
        return success, msg

    def auction_pass(self, player_id: str) -> tuple[bool, str]:
        gs = self.game_state
        if gs.phase != TurnPhase.AUCTION_RUNNING or not self._auction_engine:
            return False, "No auction in progress"

        finished, msg = self._auction_engine.pass_bid(player_id)
        if msg:
            return False, msg

        gs.auction = self._auction_engine.state
        if finished:
            winner_id, winning_bid = self._auction_engine.get_winner()
            if winner_id and winning_bid > 0:
                winner = self.get_player(winner_id)
                position = gs.auction.property_position
                if winner and winner.cash >= winning_bid:
                    winner.cash -= winning_bid
                    self.board[position]["owner_id"] = winner_id
                    winner.properties.append(position)

            # Emit final auction state so frontend can show result before clearing
            self.emit({"event": "auction_updated", "auction": gs.auction.model_dump()})

            gs.auction = None
            self._auction_engine = None
            gs.phase = TurnPhase.FREE_ACTION
            self._sync_board_to_state()
            self.emit({"event": "phase_changed", "phase": TurnPhase.FREE_ACTION,
                       "current_player_id": self.get_current_player().player_id})
        else:
            self._sync_board_to_state()
            self.emit({"event": "auction_updated", "auction": gs.auction.model_dump()})

        return True, ""

    # ---- Build/Sell/Mortgage ----

    def build_house(self, player_id: str, position: int, quantity: int = 1) -> tuple[bool, str]:
        if self.game_state.phase != TurnPhase.FREE_ACTION:
            return False, "Can only build during free action phase"
        success, msg = self.property_actions.build_house(player_id, position, quantity)
        if success:
            self._sync_board_to_state()
        return success, msg

    def sell_house(self, player_id: str, position: int, quantity: int = 1) -> tuple[bool, str]:
        if self.game_state.phase not in (TurnPhase.FREE_ACTION,):
            return False, "Can only sell during free action phase"
        success, msg = self.property_actions.sell_house(player_id, position, quantity)
        if success:
            self._sync_board_to_state()
        return success, msg

    def mortgage(self, player_id: str, position: int) -> tuple[bool, str]:
        if self.game_state.phase != TurnPhase.FREE_ACTION:
            return False, "Can only mortgage during free action phase"
        success, msg = self.property_actions.mortgage_property(player_id, position)
        if success:
            self._sync_board_to_state()
        return success, msg

    def unmortgage(self, player_id: str, position: int) -> tuple[bool, str]:
        if self.game_state.phase != TurnPhase.FREE_ACTION:
            return False, "Can only unmortgage during free action phase"
        success, msg = self.property_actions.unmortgage_property(player_id, position)
        if success:
            self._sync_board_to_state()
        return success, msg

    # ---- Trade ----

    def propose_trade(self, proposer_id: str, target_id: str, offer_cash: int,
                      offer_props: list[int], request_cash: int,
                      request_props: list[int]) -> tuple[bool, str]:
        if self.game_state.phase != TurnPhase.FREE_ACTION:
            return False, "Can only trade during free action phase"

        trade, msg = self.trade_negotiation.propose(
            proposer_id, target_id, offer_cash, offer_props, request_cash, request_props)
        if not trade:
            return False, msg

        self._pending_trade = trade
        self.game_state.pending_trade = trade
        self.game_state.phase = TurnPhase.TRADE_PENDING
        self.emit({"event": "trade_proposed", "trade": trade.model_dump()})
        self.emit({"event": "phase_changed", "phase": TurnPhase.TRADE_PENDING,
                   "current_player_id": proposer_id})
        return True, ""

    def accept_trade(self, player_id: str, trade_id: str) -> tuple[bool, str]:
        gs = self.game_state
        if not self._pending_trade or self._pending_trade.trade_id != trade_id:
            return False, "No matching trade"
        if player_id != self._pending_trade.target_id:
            return False, "Not the trade target"

        success, msg = self.trade_negotiation.execute(self._pending_trade)
        if success:
            self._pending_trade = None
            gs.pending_trade = None
            gs.phase = TurnPhase.FREE_ACTION
            self._sync_board_to_state()
            self.emit({"event": "phase_changed", "phase": TurnPhase.FREE_ACTION,
                       "current_player_id": self.get_current_player().player_id})
        return success, msg

    def reject_trade(self, player_id: str, trade_id: str) -> tuple[bool, str]:
        gs = self.game_state
        if not self._pending_trade or self._pending_trade.trade_id != trade_id:
            return False, "No matching trade"
        self._pending_trade = None
        gs.pending_trade = None
        gs.phase = TurnPhase.FREE_ACTION
        self.emit({"event": "phase_changed", "phase": TurnPhase.FREE_ACTION,
                   "current_player_id": self.get_current_player().player_id})
        return True, ""

    # ---- End Turn ----

    def end_turn(self, player_id: str) -> tuple[bool, str]:
        gs = self.game_state
        if player_id != self.get_current_player().player_id:
            return False, "Not your turn"
        if gs.phase != TurnPhase.FREE_ACTION:
            return False, f"Cannot end turn in phase {gs.phase}"

        # If rolled doubles, same player rolls again (unless went to jail)
        if gs.doubles_streak > 0:
            gs.phase = TurnPhase.WAITING_FOR_ROLL
            self.emit({"event": "phase_changed", "phase": TurnPhase.WAITING_FOR_ROLL,
                       "current_player_id": player_id})
            return True, ""

        # Move to next non-bankrupt player
        active_players = [i for i, p in enumerate(gs.players) if not p.is_bankrupt]
        if not active_players:
            return True, ""

        current_idx = gs.current_player_index
        next_idx = None
        for i in range(1, len(gs.players) + 1):
            candidate = (current_idx + i) % len(gs.players)
            if candidate in active_players:
                next_idx = candidate
                break

        gs.current_player_index = next_idx
        gs.turn_number += 1
        gs.doubles_streak = 0
        next_player = gs.players[next_idx]

        if next_player.in_jail:
            gs.phase = TurnPhase.IN_JAIL_DECISION
        else:
            gs.phase = TurnPhase.WAITING_FOR_ROLL

        self._sync_board_to_state()
        self.emit({"event": "phase_changed", "phase": gs.phase,
                   "current_player_id": next_player.player_id})
        return True, ""

    # ---- Persistence ----

    def get_save_state(self) -> dict:
        """Serialize engine state for persistence."""
        self._sync_board_to_state()
        return {
            "board": {str(k): v for k, v in self.board.items()},
            "game_state": self.game_state.model_dump(),
            "chance_deck": self.chance_deck.to_state(),
            "cc_deck": self.cc_deck.to_state(),
        }

    @classmethod
    def restore_from_save(cls, save: dict) -> "GameEngine":
        """Reconstruct a GameEngine from persisted state."""
        from app.engine.cards import CardDeck
        from app.engine.actions import PropertyActions
        from app.engine.bankruptcy import BankruptcyResolver
        from app.engine.trade import TradeNegotiation
        from app.engine.auction import AuctionEngine
        from app.models.game import GameState

        obj = object.__new__(cls)
        obj.board = {int(k): v for k, v in save["board"].items()}
        obj.game_state = GameState.model_validate(save["game_state"])
        obj.game_id = obj.game_state.game_id
        obj.players_list = obj.game_state.players
        obj.chance_deck = CardDeck.from_state(save["chance_deck"])
        obj.cc_deck = CardDeck.from_state(save["cc_deck"])
        obj._event_handlers = []
        obj._pending_trade = obj.game_state.pending_trade

        # Restore auction engine wrapper if an auction was in progress
        if obj.game_state.auction:
            ae = object.__new__(AuctionEngine)
            ae.state = obj.game_state.auction
            obj._auction_engine = ae
        else:
            obj._auction_engine = None

        obj.property_actions = PropertyActions(obj)
        obj.bankruptcy_resolver = BankruptcyResolver(obj)
        obj.trade_negotiation = TradeNegotiation(obj)
        return obj
