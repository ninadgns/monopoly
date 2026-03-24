"use client";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";

export function BankruptcyModal() {
  const { closeModal } = useUIStore();
  const { state, myPlayerId } = useGameStore();
  const me = state?.players.find((p) => p.player_id === myPlayerId);

  return (
    <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50">
      <div className="bg-slate-800 rounded-xl p-8 w-80 text-center shadow-2xl">
        <div className="text-6xl mb-4">💸</div>
        <h2 className="text-2xl font-bold text-red-400 mb-2">Bankrupt!</h2>
        <p className="text-slate-300 mb-6">
          {me?.is_bankrupt ? "You are bankrupt. Better luck next time!" : "A player has gone bankrupt."}
        </p>
        <button onClick={closeModal} className="px-6 py-2 bg-slate-600 text-white rounded-lg">
          OK
        </button>
      </div>
    </div>
  );
}
