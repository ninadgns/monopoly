"use client";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";
import { BOARD_SPACES, COLOR_GROUP_COLORS } from "@/lib/boardData";
import type { ClientMessage } from "@/types/ws";
import type { ColorGroup } from "@/types/game";

interface Props {
  send: (msg: ClientMessage) => void;
}

// Number of properties in each color group
const COLOR_GROUP_SIZE: Record<string, number> = {};
for (const s of BOARD_SPACES) {
  if (s.color_group) COLOR_GROUP_SIZE[s.color_group] = (COLOR_GROUP_SIZE[s.color_group] ?? 0) + 1;
}

export function BuildModal({ send }: Props) {
  const { closeModal } = useUIStore();
  const { myPlayerId, state } = useGameStore();

  if (!state) return null;

  const currentPlayer = state.players[state.current_player_index];
  const isMyTurn = currentPlayer?.player_id === myPlayerId && state.phase === "FREE_ACTION";

  // Count how many of each color group I own (live state)
  const groupOwned: Record<string, number> = {};
  for (const s of state.board) {
    if (s.owner_id === myPlayerId && s.type === "property" && s.color_group) {
      groupOwned[s.color_group] = (groupOwned[s.color_group] ?? 0) + 1;
    }
  }

  const hasMonopoly = (cg: string) =>
    (groupOwned[cg] ?? 0) === (COLOR_GROUP_SIZE[cg] ?? Infinity);

  // A space is relevant if:
  //   • has monopoly + not mortgaged → can build
  //   • has houses > 0               → can sell (always, even if monopoly somehow broken)
  const relevantSpaces = state.board.filter((s) => {
    if (s.owner_id !== myPlayerId || s.type !== "property" || !s.color_group) return false;
    const canBuild = !s.mortgaged && hasMonopoly(s.color_group);
    const canSell  = (s.houses ?? 0) > 0;
    return canBuild || canSell;
  });

  // Sort by color group then position for a tidy display
  relevantSpaces.sort((a, b) => {
    const cg = (a.color_group ?? "").localeCompare(b.color_group ?? "");
    return cg !== 0 ? cg : a.position - b.position;
  });

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="bg-slate-800 rounded-xl p-6 w-80 shadow-2xl max-h-[80vh] overflow-y-auto">
        <h2 className="text-xl font-bold text-green-400 mb-1">Build / Sell Houses</h2>
        <div className="text-xs text-slate-400 mb-4">
          Bank: {state.houses_in_bank} houses · {state.hotels_in_bank} hotels
        </div>

        <div className="space-y-2">
          {relevantSpaces.map((s) => {
            const houses = s.houses ?? 0;
            const cg = s.color_group as ColorGroup;
            const monopoly = hasMonopoly(s.color_group!);
            const canBuild = isMyTurn && monopoly && !s.mortgaged && houses < 5 &&
              (houses < 4 ? state.houses_in_bank > 0 : state.hotels_in_bank > 0);
            const canSell  = isMyTurn && houses > 0;

            return (
              <div key={s.position} className="bg-slate-700 rounded-lg px-3 py-2">
                <div className="flex items-center gap-2 mb-2">
                  <div
                    className="w-3 h-3 rounded-full flex-shrink-0"
                    style={{ backgroundColor: COLOR_GROUP_COLORS[cg] ?? "#888" }}
                  />
                  <span className="text-white text-sm flex-1 min-w-0 truncate">{s.name}</span>
                  <span className="text-xs text-slate-300 flex-shrink-0">
                    {houses === 5 ? "🏨" : houses > 0 ? `🏠×${houses}` : "—"}
                  </span>
                </div>
                <div className="flex gap-1">
                  <button
                    onClick={() => send({ action: "build_house", position: s.position })}
                    disabled={!canBuild}
                    className="flex-1 text-xs py-1 bg-green-700 hover:bg-green-600 disabled:bg-slate-600 disabled:opacity-40 text-white rounded"
                  >
                    + Build
                  </button>
                  <button
                    onClick={() => send({ action: "sell_house", position: s.position })}
                    disabled={!canSell}
                    className="flex-1 text-xs py-1 bg-red-700 hover:bg-red-600 disabled:bg-slate-600 disabled:opacity-40 text-white rounded"
                  >
                    − Sell
                  </button>
                </div>
              </div>
            );
          })}

          {relevantSpaces.length === 0 && (
            <p className="text-slate-400 text-center text-sm py-4">
              No monopolies yet — own all properties in a color group to build.
            </p>
          )}
        </div>

        <button onClick={closeModal} className="w-full mt-4 py-2 bg-slate-600 hover:bg-slate-500 text-white rounded-lg text-sm">
          Close
        </button>
      </div>
    </div>
  );
}
