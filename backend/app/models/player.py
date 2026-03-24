from pydantic import BaseModel, Field


class PlayerState(BaseModel):
    player_id: str
    name: str
    token: str  # color token identifier
    cash: int = 1500
    position: int = 0
    jail_turns: int = 0  # 0 = not in jail, 1-3 = jail turns remaining
    in_jail: bool = False
    get_out_of_jail_cards: int = 0
    properties: list[int] = Field(default_factory=list)  # list of positions owned
    is_bankrupt: bool = False
    doubles_streak: int = 0

    @property
    def net_worth(self) -> int:
        """Approximate net worth (without board access)."""
        return self.cash
