import { create } from "zustand";
import type { AuctionState, TradeOffer } from "@/types/game";

export type ModalType =
  | "auction"
  | "trade"
  | "mortgage"
  | "build"
  | "bankruptcy"
  | "card"
  | "income_tax"
  | "jail_decision"
  | "game_over"
  | "deed";

export interface Toast {
  id: string;
  message: string;
  type: "info" | "success" | "error" | "warning";
}

interface UIStore {
  activeModal: ModalType | null;
  inspectedPosition: number | null;
  rollingDice: boolean;
  movingPlayer: string | null;
  toasts: Toast[];
  lastCard: { deck: string; card_text: string; effect: Record<string, unknown>; player_id: string; player_name: string } | null;
  pendingTrade: TradeOffer | null;
  auctionState: AuctionState | null;
  playerDisplayPositions: Record<string, number>;
  openModal: (modal: ModalType) => void;
  closeModal: () => void;
  inspectSpace: (position: number) => void;
  setRollingDice: (rolling: boolean) => void;
  setMovingPlayer: (id: string | null) => void;
  addToast: (message: string, type?: Toast["type"]) => void;
  removeToast: (id: string) => void;
  setLastCard: (card: UIStore["lastCard"]) => void;
  setPendingTrade: (trade: TradeOffer | null) => void;
  setAuctionState: (auction: AuctionState | null) => void;
  setPlayerDisplayPosition: (playerId: string, pos: number) => void;
  clearPlayerDisplayPosition: (playerId: string) => void;
}

export const useUIStore = create<UIStore>((set) => ({
  activeModal: null,
  inspectedPosition: null,
  rollingDice: false,
  movingPlayer: null,
  toasts: [],
  lastCard: null,
  pendingTrade: null,
  auctionState: null,
  playerDisplayPositions: {},
  openModal: (modal) => set({ activeModal: modal }),
  closeModal: () => set({ activeModal: null }),
  inspectSpace: (position) => set({ inspectedPosition: position, activeModal: "deed" }),
  setRollingDice: (rolling) => set({ rollingDice: rolling }),
  setMovingPlayer: (id) => set({ movingPlayer: id }),
  addToast: (message, type = "info") =>
    set((s) => ({
      toasts: [...s.toasts, { id: Date.now().toString(), message, type }],
    })),
  removeToast: (id) =>
    set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
  setLastCard: (card) => set({ lastCard: card }),
  setPendingTrade: (trade) => set({ pendingTrade: trade }),
  setAuctionState: (auction) => set({ auctionState: auction }),
  setPlayerDisplayPosition: (playerId, pos) =>
    set((s) => ({ playerDisplayPositions: { ...s.playerDisplayPositions, [playerId]: pos } })),
  clearPlayerDisplayPosition: (playerId) =>
    set((s) => {
      const next = { ...s.playerDisplayPositions };
      delete next[playerId];
      return { playerDisplayPositions: next };
    }),
}));
