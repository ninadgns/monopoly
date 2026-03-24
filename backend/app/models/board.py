from enum import Enum
from pydantic import BaseModel


class SpaceType(str, Enum):
    GO = "go"
    PROPERTY = "property"
    RAILROAD = "railroad"
    UTILITY = "utility"
    TAX = "tax"
    CHANCE = "chance"
    COMMUNITY_CHEST = "community_chest"
    JAIL = "jail"
    GO_TO_JAIL = "go_to_jail"
    FREE_PARKING = "free_parking"


class ColorGroup(str, Enum):
    BROWN = "brown"
    LIGHT_BLUE = "light_blue"
    PINK = "pink"
    ORANGE = "orange"
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    DARK_BLUE = "dark_blue"


class Space(BaseModel):
    position: int
    name: str
    type: SpaceType


class Property(Space):
    type: SpaceType = SpaceType.PROPERTY
    color_group: ColorGroup
    price: int
    house_cost: int
    rents: list[int]  # [base, 1h, 2h, 3h, 4h, hotel]
    mortgage_value: int
    owner_id: str | None = None
    houses: int = 0  # 0-4 houses, 5 = hotel
    mortgaged: bool = False


class Railroad(Space):
    type: SpaceType = SpaceType.RAILROAD
    price: int = 200
    mortgage_value: int = 100
    owner_id: str | None = None
    mortgaged: bool = False


class Utility(Space):
    type: SpaceType = SpaceType.UTILITY
    price: int = 150
    mortgage_value: int = 75
    owner_id: str | None = None
    mortgaged: bool = False


class Tax(Space):
    type: SpaceType = SpaceType.TAX
    amount: int  # 0 for income tax (player chooses)
