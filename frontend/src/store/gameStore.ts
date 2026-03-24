import { create } from "zustand";
import type { GameState, TurnPhase } from "@/types/game";

interface GameStore {
  state: GameState | null;
  myPlayerId: string | null;
  roomId: string | null;
  phase: TurnPhase | null;
  applyStateSync: (s: GameState) => void;
  setPlayerId: (id: string) => void;
  setRoomId: (id: string) => void;
  reset: () => void;
}

export const useGameStore = create<GameStore>((set) => ({
  state: null,
  myPlayerId: null,
  roomId: null,
  phase: null,
  applyStateSync: (s) => set({ state: s, phase: s.phase }),
  setPlayerId: (id) => set({ myPlayerId: id }),
  setRoomId: (id) => set({ roomId: id }),
  reset: () => set({ state: null, myPlayerId: null, roomId: null, phase: null }),
}));
