from app.models.board import SpaceType, ColorGroup
from app.engine.board import COLOR_GROUP_SIZES


class RentCalculator:
    def __init__(self, board: list[dict], players: list):
        self.board = {s["position"]: s for s in board}
        self.players = {p.player_id: p for p in players}

    def calculate_rent(self, position: int, dice_sum: int, landing_player_id: str) -> int:
        space = self.board[position]
        space_type = space.get("type")

        if space_type == SpaceType.PROPERTY:
            return self._property_rent(space, position)
        elif space_type == SpaceType.RAILROAD:
            return self._railroad_rent(space)
        elif space_type == SpaceType.UTILITY:
            return self._utility_rent(space, dice_sum)
        return 0

    def _property_rent(self, space: dict, position: int) -> int:
        if space.get("mortgaged"):
            return 0

        owner_id = space.get("owner_id")
        if not owner_id:
            return 0

        houses = space.get("houses", 0)
        rents = space["rents"]

        if houses == 0:
            # Check for monopoly (all in group owned by same player, none mortgaged)
            if self._has_monopoly(owner_id, space.get("color_group")):
                return rents[0] * 2  # Double rent for monopoly
            return rents[0]
        else:
            return rents[min(houses, 5)]  # houses=5 is hotel

    def _railroad_rent(self, space: dict) -> int:
        if space.get("mortgaged"):
            return 0

        owner_id = space.get("owner_id")
        if not owner_id:
            return 0

        owned_railroads = sum(
            1 for pos, s in self.board.items()
            if s.get("type") == SpaceType.RAILROAD
            and s.get("owner_id") == owner_id
            and not s.get("mortgaged")
        )
        rent_map = {1: 25, 2: 50, 3: 100, 4: 200}
        return rent_map.get(owned_railroads, 0)

    def _utility_rent(self, space: dict, dice_sum: int) -> int:
        if space.get("mortgaged"):
            return 0

        owner_id = space.get("owner_id")
        if not owner_id:
            return 0

        owned_utilities = sum(
            1 for pos, s in self.board.items()
            if s.get("type") == SpaceType.UTILITY
            and s.get("owner_id") == owner_id
            and not s.get("mortgaged")
        )
        multiplier = 10 if owned_utilities == 2 else 4
        return multiplier * dice_sum

    def _has_monopoly(self, owner_id: str, color_group: str) -> bool:
        if not color_group:
            return False
        group_size = COLOR_GROUP_SIZES.get(color_group, 0)
        owned_count = sum(
            1 for s in self.board.values()
            if s.get("type") == SpaceType.PROPERTY
            and s.get("color_group") == color_group
            and s.get("owner_id") == owner_id
            and not s.get("mortgaged")
        )
        return owned_count == group_size
