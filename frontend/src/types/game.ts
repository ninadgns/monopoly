export type SpaceType =
  | "go"
  | "property"
  | "railroad"
  | "utility"
  | "tax"
  | "chance"
  | "community_chest"
  | "jail"
  | "go_to_jail"
  | "free_parking";

export type ColorGroup =
  | "brown"
  | "light_blue"
  | "pink"
  | "orange"
  | "red"
  | "yellow"
  | "green"
  | "dark_blue";

export type TurnPhase =
  | "WAITING_FOR_ROLL"
  | "IN_JAIL_DECISION"
  | "ROLLED"
  | "AWAITING_BUY"
  | "CARD_DRAWN"
  | "FREE_ACTION"
  | "AUCTION_RUNNING"
  | "TRADE_PENDING"
  | "GAME_OVER";

export interface BoardSpace {
  position: number;
  name: string;
  type: SpaceType;
  color_group?: ColorGroup;
  price?: number;
  house_cost?: number;
  rents?: number[];
  mortgage_value?: number;
  owner_id?: string | null;
  houses?: number;
  mortgaged?: boolean;
  amount?: number;
}

export interface PlayerState {
  player_id: string;
  name: string;
  token: string;
  cash: number;
  position: number;
  jail_turns: number;
  in_jail: boolean;
  get_out_of_jail_cards: number;
  properties: number[];
  is_bankrupt: boolean;
  doubles_streak: number;
}

export interface AuctionState {
  property_position: number;
  current_bid: number;
  current_bidder_id: string | null;
  active_bidders: string[];
  passed_bidders: string[];
  round: number;
  finished: boolean;
  winner_id: string | null;
}

export interface TradeOffer {
  trade_id: string;
  proposer_id: string;
  target_id: string;
  offer_cash: number;
  offer_properties: number[];
  request_cash: number;
  request_properties: number[];
  status: string;
}

export interface GameState {
  game_id: string;
  players: PlayerState[];
  board: BoardSpace[];
  current_player_index: number;
  phase: TurnPhase;
  dice: [number, number];
  doubles_streak: number;
  houses_in_bank: number;
  hotels_in_bank: number;
  free_parking_pot: number;
  auction: AuctionState | null;
  pending_trade: TradeOffer | null;
  last_card: { deck: string; text: string; effect: Record<string, unknown> } | null;
  turn_number: number;
  winner_id: string | null;
}

export interface RoomState {
  room_id: string;
  room_name: string;
  host_id: string;
  players: PlayerState[];
  phase: "lobby" | "playing" | "finished";
  game: GameState | null;
  max_players: number;
}
