from app.models.board import SpaceType, ColorGroup
from app.engine.board import COLOR_GROUP_SIZES, BUILDING_COSTS


class PropertyActions:
    def __init__(self, game_engine):
        self.engine = game_engine

    def buy_property(self, player_id: str, position: int) -> tuple[bool, str]:
        player = self.engine.get_player(player_id)
        space = self.engine.board[position]
        price = space.get("price", 0)

        if space.get("owner_id"):
            return False, "Property already owned"
        if player.cash < price:
            return False, "Insufficient funds"

        player.cash -= price
        space["owner_id"] = player_id
        player.properties.append(position)
        return True, ""

    def mortgage_property(self, player_id: str, position: int) -> tuple[bool, str]:
        player = self.engine.get_player(player_id)
        space = self.engine.board[position]

        if space.get("owner_id") != player_id:
            return False, "You don't own this property"
        if space.get("mortgaged"):
            return False, "Property already mortgaged"
        if space.get("houses", 0) > 0:
            return False, "Must sell all houses/hotels before mortgaging"

        mortgage_value = space["mortgage_value"]
        player.cash += mortgage_value
        space["mortgaged"] = True
        return True, ""

    def unmortgage_property(self, player_id: str, position: int) -> tuple[bool, str]:
        player = self.engine.get_player(player_id)
        space = self.engine.board[position]

        if space.get("owner_id") != player_id:
            return False, "You don't own this property"
        if not space.get("mortgaged"):
            return False, "Property is not mortgaged"

        mortgage_value = space["mortgage_value"]
        unmortgage_cost = int(mortgage_value * 1.1)  # principal + 10%

        if player.cash < unmortgage_cost:
            return False, f"Need ${unmortgage_cost} to unmortgage (principal ${mortgage_value} + 10% fee)"

        player.cash -= unmortgage_cost
        space["mortgaged"] = False
        return True, ""

    def build_house(self, player_id: str, position: int, quantity: int = 1) -> tuple[bool, str]:
        player = self.engine.get_player(player_id)
        space = self.engine.board[position]

        if space.get("type") != SpaceType.PROPERTY:
            return False, "Can only build on properties"
        if space.get("owner_id") != player_id:
            return False, "You don't own this property"
        if space.get("mortgaged"):
            return False, "Cannot build on mortgaged property"

        color_group = space.get("color_group")
        if not self._has_monopoly(player_id, color_group):
            return False, "Must own all properties in color group to build"

        # Even building rule: max 1 house difference in group
        group_spaces = [s for s in self.engine.board.values()
                        if s.get("color_group") == color_group]

        current_houses = space.get("houses", 0)

        for q in range(quantity):
            current_houses_after = current_houses + q + 1
            if current_houses_after > 5:
                return False, "Cannot have more than 4 houses or 1 hotel"

            # Check even building
            for gs in group_spaces:
                if gs["position"] != position:
                    if current_houses_after > gs.get("houses", 0) + 1:
                        return False, "Even building rule: cannot have more than 1 house difference"

            # Check if building hotel (5th house = hotel)
            if current_houses_after == 5:
                if self.engine.game_state.hotels_in_bank < 1:
                    return False, "No hotels available in bank"
            else:
                if self.engine.game_state.houses_in_bank < 1:
                    return False, "No houses available in bank"

        # Calculate cost
        house_cost = BUILDING_COSTS.get(color_group, 100)
        total_cost = house_cost * quantity

        if player.cash < total_cost:
            return False, f"Insufficient funds. Need ${total_cost}"

        # Execute building
        for q in range(quantity):
            new_houses = space.get("houses", 0) + 1
            if new_houses == 5:  # hotel
                # Return 4 houses to bank (exchange)
                self.engine.game_state.houses_in_bank += 4
                self.engine.game_state.hotels_in_bank -= 1
            else:
                self.engine.game_state.houses_in_bank -= 1
            space["houses"] = new_houses

        player.cash -= total_cost
        return True, ""

    def sell_house(self, player_id: str, position: int, quantity: int = 1) -> tuple[bool, str]:
        player = self.engine.get_player(player_id)
        space = self.engine.board[position]

        if space.get("owner_id") != player_id:
            return False, "You don't own this property"

        current_houses = space.get("houses", 0)
        if current_houses < quantity:
            return False, "Not enough houses to sell"

        color_group = space.get("color_group")
        house_cost = BUILDING_COSTS.get(color_group, 100)

        for q in range(quantity):
            remaining = current_houses - q - 1
            # Even building rule for selling
            group_spaces = [s for s in self.engine.board.values()
                            if s.get("color_group") == color_group]
            for gs in group_spaces:
                if gs["position"] != position:
                    if remaining < gs.get("houses", 0) - 1:
                        return False, "Even building rule: cannot have more than 1 house difference"

        # Execute sale
        for q in range(quantity):
            h = space.get("houses", 0)
            if h == 5:  # selling hotel
                # Get 4 houses back if available
                if self.engine.game_state.houses_in_bank >= 4:
                    self.engine.game_state.houses_in_bank -= 4
                    self.engine.game_state.hotels_in_bank += 1
                else:
                    return False, "Not enough houses in bank to exchange hotel"
            else:
                self.engine.game_state.houses_in_bank += 1
            space["houses"] = h - 1
            player.cash += house_cost // 2  # sell at half price

        return True, ""

    def _has_monopoly(self, owner_id: str, color_group: str) -> bool:
        if not color_group:
            return False
        group_size = COLOR_GROUP_SIZES.get(color_group, 0)
        owned_count = sum(
            1 for s in self.engine.board.values()
            if s.get("type") == SpaceType.PROPERTY
            and s.get("color_group") == color_group
            and s.get("owner_id") == owner_id
        )
        return owned_count == group_size
