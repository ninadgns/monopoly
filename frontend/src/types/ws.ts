import type { GameState, AuctionState, TradeOffer, TurnPhase, PlayerState, RoomState } from "./game";

// Client → Server
export type ClientMessage =
  | { action: "join_room"; player_name: string; token: string }
  | { action: "start_game" }
  | { action: "roll_dice" }
  | { action: "jail_decision"; choice: "pay_fine" | "use_card" | "roll" }
  | { action: "buy_property" }
  | { action: "decline_property" }
  | { action: "income_tax_choice"; choice: "flat" | "percent" }
  | { action: "build_house"; position: number; quantity?: number }
  | { action: "sell_house"; position: number; quantity?: number }
  | { action: "mortgage"; position: number }
  | { action: "unmortgage"; position: number }
  | { action: "auction_bid"; amount: number }
  | { action: "auction_pass" }
  | { action: "propose_trade"; target_player_id: string; offer_cash?: number; offer_properties?: number[]; request_cash?: number; request_properties?: number[] }
  | { action: "accept_trade"; trade_id: string }
  | { action: "reject_trade"; trade_id: string }
  | { action: "counter_trade"; trade_id: string; offer_cash?: number; offer_properties?: number[]; request_cash?: number; request_properties?: number[] }
  | { action: "end_turn" };

// Server → Client
export type ServerEvent =
  | { event: "room_joined"; player_id: string; room: RoomState }
  | { event: "game_started"; state: GameState }
  | { event: "state_sync"; state: GameState }
  | { event: "room_updated"; room: RoomState }
  | { event: "dice_rolled"; player_id: string; die1: number; die2: number; is_doubles: boolean; doubles_streak: number }
  | { event: "player_moved"; player_id: string; from_pos: number; to_pos: number; passed_go: boolean }
  | { event: "phase_changed"; phase: TurnPhase; current_player_id: string }
  | { event: "card_drawn"; deck: string; card_text: string; effect: Record<string, unknown>; player_id: string; player_name: string }
  | { event: "auction_updated"; auction: AuctionState }
  | { event: "trade_proposed"; trade: TradeOffer }
  | { event: "player_bankrupt"; player_id: string; creditor_id: string | null }
  | { event: "game_over"; winner_id: string; final_scores: Record<string, number> }
  | { event: "player_joined"; player: PlayerState }
  | { event: "player_left"; player_id: string }
  | { event: "rent_collected"; payer_id: string; owner_id: string; amount: number; position: number }
  | { event: "property_purchased"; player_id: string; position: number; price: number }
  | { event: "sent_to_jail"; player_id: string }
  | { event: "tax_paid"; player_id: string; amount: number; tax_type: string }
  | { event: "error"; code: string; message: string };
