"use client";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";
import { BOARD_SPACES, COLOR_GROUP_COLORS } from "@/lib/boardData";
import type { ClientMessage } from "@/types/ws";

interface Props {
  send: (msg: ClientMessage) => void;
}

export function MortgageModal({ send }: Props) {
  const { closeModal } = useUIStore();
  const { myPlayerId, state } = useGameStore();

  if (!state) return null;

  const currentPlayer = state.players[state.current_player_index];
  const isMyTurn = currentPlayer?.player_id === myPlayerId && state.phase === "FREE_ACTION";
  const mySpaces = state.board.filter((s) => s.owner_id === myPlayerId);

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="bg-slate-800 rounded-xl p-6 w-80 shadow-2xl max-h-screen overflow-y-auto">
        <h2 className="text-xl font-bold text-orange-400 mb-4">Mortgage / Unmortgage</h2>
        <div className="space-y-2">
          {mySpaces.map((s) => {
            const staticSpace = BOARD_SPACES.find((bs) => bs.position === s.position);
            return (
              <div key={s.position} className="flex items-center gap-2 bg-slate-700 rounded-lg px-3 py-2">
                {s.color_group && (
                  <div
                    className="w-3 h-3 rounded-full flex-shrink-0"
                    style={{ backgroundColor: COLOR_GROUP_COLORS[s.color_group] }}
                  />
                )}
                <span className="text-white text-sm flex-1 truncate">{s.name}</span>
                {s.mortgaged ? (
                  <button
                    onClick={() => send({ action: "unmortgage", position: s.position })}
                    disabled={!isMyTurn}
                    className="text-xs px-2 py-1 bg-green-700 hover:bg-green-600 text-white rounded disabled:opacity-40"
                  >
                    Unmortgage (${Math.floor((s.mortgage_value ?? 0) * 1.1)})
                  </button>
                ) : (
                  <button
                    onClick={() => send({ action: "mortgage", position: s.position })}
                    disabled={!isMyTurn || (s.houses ?? 0) > 0}
                    className="text-xs px-2 py-1 bg-orange-700 hover:bg-orange-600 text-white rounded disabled:opacity-40"
                  >
                    Mortgage (${s.mortgage_value})
                  </button>
                )}
              </div>
            );
          })}
          {mySpaces.length === 0 && (
            <p className="text-slate-400 text-center text-sm">You own no properties.</p>
          )}
        </div>
        <button
          onClick={closeModal}
          className="w-full mt-4 py-2 bg-slate-600 hover:bg-slate-500 text-white rounded-lg"
        >
          Close
        </button>
      </div>
    </div>
  );
}
