import random
from dataclasses import dataclass, field


@dataclass
class Card:
    text: str
    effect: dict  # e.g. {"type": "move", "target": 0} or {"type": "cash", "amount": 200}


CHANCE_CARDS = [
    Card("Advance to GO (Collect $200)", {"type": "move_to", "target": 0, "collect_go": True}),
    Card("Advance to Illinois Ave. If you pass Go, collect $200.", {"type": "move_to", "target": 24, "collect_go": True}),
    Card("Advance to St. Charles Place. If you pass Go, collect $200.", {"type": "move_to", "target": 11, "collect_go": True}),
    Card("Advance token to nearest Utility. If unowned, you may buy it from the Bank. If owned, throw dice and pay owner a total ten times amount thrown.", {"type": "nearest_utility"}),
    Card("Advance token to the nearest Railroad and pay owner twice the rental to which they are otherwise entitled. If Railroad is unowned, you may buy it from the Bank.", {"type": "nearest_railroad"}),
    Card("Bank pays you dividend of $50.", {"type": "cash", "amount": 50}),
    Card("Get Out of Jail Free. This card may be kept until needed or sold.", {"type": "get_out_of_jail"}),
    Card("Go Back 3 Spaces.", {"type": "move_relative", "amount": -3}),
    Card("Go to Jail. Go directly to jail, do not pass Go, do not collect $200.", {"type": "go_to_jail"}),
    Card("Make general repairs on all your property. For each house pay $25. For each hotel pay $100.", {"type": "repairs", "house_cost": 25, "hotel_cost": 100}),
    Card("Speeding fine $15.", {"type": "cash", "amount": -15}),
    Card("Take a trip to Reading Railroad. If you pass Go, collect $200.", {"type": "move_to", "target": 5, "collect_go": True}),
    Card("Take a walk on the Boardwalk. Advance token to Boardwalk.", {"type": "move_to", "target": 39, "collect_go": False}),
    Card("You have been elected Chairman of the Board. Pay each player $50.", {"type": "pay_each_player", "amount": 50}),
    Card("Your building loan matures. Collect $150.", {"type": "cash", "amount": 150}),
    Card("You have won a crossword competition. Collect $100.", {"type": "cash", "amount": 100}),
]

COMMUNITY_CHEST_CARDS = [
    Card("Advance to GO (Collect $200)", {"type": "move_to", "target": 0, "collect_go": True}),
    Card("Bank error in your favor. Collect $200.", {"type": "cash", "amount": 200}),
    Card("Doctor's fee. Pay $50.", {"type": "cash", "amount": -50}),
    Card("From sale of stock you get $50.", {"type": "cash", "amount": 50}),
    Card("Get Out of Jail Free. This card may be kept until needed or traded.", {"type": "get_out_of_jail"}),
    Card("Go to Jail. Go directly to jail, do not pass Go, do not collect $200.", {"type": "go_to_jail"}),
    Card("Grand Opera Night. Collect $50 from every player for opening night seats.", {"type": "collect_from_each_player", "amount": 50}),
    Card("Holiday Fund matures. Receive $100.", {"type": "cash", "amount": 100}),
    Card("Income tax refund. Collect $20.", {"type": "cash", "amount": 20}),
    Card("It is your birthday. Collect $10 from every player.", {"type": "collect_from_each_player", "amount": 10}),
    Card("Life insurance matures. Collect $100.", {"type": "cash", "amount": 100}),
    Card("Pay hospital fees of $100.", {"type": "cash", "amount": -100}),
    Card("Pay school fees of $150.", {"type": "cash", "amount": -150}),
    Card("Receive $25 consultancy fee.", {"type": "cash", "amount": 25}),
    Card("You are assessed for street repairs. $40 per house. $115 per hotel.", {"type": "repairs", "house_cost": 40, "hotel_cost": 115}),
    Card("You have won second prize in a beauty contest. Collect $10.", {"type": "cash", "amount": 10}),
    Card("You inherit $100.", {"type": "cash", "amount": 100}),
]


class CardDeck:
    def __init__(self, cards: list[Card]):
        self.deck = list(cards)
        random.shuffle(self.deck)
        self._held_cards: list[Card] = []  # get out of jail free cards

    def draw(self) -> Card:
        if not self.deck:
            self.deck = [c for c in (CHANCE_CARDS if len(self._held_cards) < 16 else COMMUNITY_CHEST_CARDS) if c not in self._held_cards]
            random.shuffle(self.deck)
        card = self.deck.pop(0)
        return card

    def return_card(self, card: Card):
        """Return a held card (get out of jail free) back to the deck."""
        self.deck.append(card)

    def to_state(self) -> list[dict]:
        """Serialize remaining deck for persistence."""
        return [{"text": c.text, "effect": c.effect} for c in self.deck]

    @classmethod
    def from_state(cls, state: list[dict]) -> "CardDeck":
        """Restore a deck from persisted state (preserves draw order)."""
        obj = object.__new__(cls)
        obj.deck = [Card(text=c["text"], effect=c["effect"]) for c in state]
        obj._held_cards = []
        return obj
