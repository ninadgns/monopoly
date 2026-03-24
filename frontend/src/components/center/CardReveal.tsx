"use client";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";

export function CardReveal() {
  const { lastCard, closeModal } = useUIStore();
  const { myPlayerId } = useGameStore();

  if (!lastCard) return null;

  const isChance = lastCard.deck === "chance";
  const isMe = lastCard.player_id === myPlayerId;
  const drawerLabel = isMe ? "You drew" : `${lastCard.player_name} drew`;

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div
        className={`w-80 rounded-xl shadow-2xl text-center overflow-hidden ${
          isChance ? "border-4 border-orange-400" : "border-4 border-blue-400"
        }`}
      >
        {/* Header */}
        <div className={`px-5 py-3 ${isChance ? "bg-orange-500" : "bg-blue-500"}`}>
          <p className="text-white/80 text-xs font-medium mb-0.5">{drawerLabel}</p>
          <h2 className="text-white text-lg font-bold">
            {isChance ? "? Chance" : "Community Chest"}
          </h2>
        </div>

        {/* Card text */}
        <div className={`px-6 py-5 ${isChance ? "bg-orange-50" : "bg-blue-50"}`}>
          <p className="text-gray-800 text-sm leading-relaxed">{lastCard.card_text}</p>
        </div>

        {/* Action */}
        <div className={`px-5 py-3 ${isChance ? "bg-orange-100" : "bg-blue-100"}`}>
          <button
            onClick={closeModal}
            className={`w-full py-2 rounded-lg font-bold text-white ${
              isChance ? "bg-orange-500 hover:bg-orange-400" : "bg-blue-500 hover:bg-blue-400"
            }`}
          >
            OK
          </button>
        </div>
      </div>
    </div>
  );
}
