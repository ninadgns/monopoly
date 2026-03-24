"use client";
import { useState } from "react";
import type { PlayerState, BoardSpace } from "@/types/game";
import { TOKEN_COLORS, COLOR_GROUP_COLORS } from "@/lib/boardData";
import { useGameStore } from "@/store/gameStore";
import type { ColorGroup } from "@/types/game";

interface Props {
  players: PlayerState[];
  currentPlayerId: string;
}

function PropertyRow({ space }: { space: BoardSpace }) {
  const color = space.color_group ? COLOR_GROUP_COLORS[space.color_group as ColorGroup] : null;
  const houses = space.houses ?? 0;

  return (
    <div className={`flex items-center gap-1.5 py-0.5 ${space.mortgaged ? "opacity-50" : ""}`}>
      {color
        ? <div className="w-2 h-2 rounded-full flex-shrink-0" style={{ backgroundColor: color }} />
        : <div className="w-2 h-2 flex-shrink-0" />
      }
      <span className="text-xs text-slate-300 truncate flex-1">{space.name}</span>
      {space.mortgaged && (
        <span className="text-xs text-orange-400 font-bold flex-shrink-0">M</span>
      )}
      {!space.mortgaged && houses > 0 && (
        <span className="text-xs flex-shrink-0">
          {houses === 5
            ? <span className="text-red-400 font-bold">H</span>
            : <span className="text-green-400">{houses}🏠</span>
          }
        </span>
      )}
    </div>
  );
}

export function PlayerList({ players, currentPlayerId }: Props) {
  const { myPlayerId, state } = useGameStore();
  const [expandedId, setExpandedId] = useState<string | null>(myPlayerId);

  const boardMap = new Map((state?.board ?? []).map((s) => [s.position, s]));

  return (
    <div className="p-3 space-y-2">
      <h2 className="text-xs font-bold text-slate-400 uppercase tracking-wide px-1">Players</h2>
      {players.map((p) => {
        const isExpanded = expandedId === p.player_id;
        const ownedSpaces = p.properties
          .map((pos) => boardMap.get(pos))
          .filter((s): s is BoardSpace => s !== undefined)
          .sort((a, b) => (a.color_group ?? "").localeCompare(b.color_group ?? "") || a.position - b.position);

        return (
          <div
            key={p.player_id}
            className={`rounded-lg border transition-colors ${
              p.player_id === currentPlayerId
                ? "border-yellow-400 bg-slate-700"
                : "border-slate-600 bg-slate-800"
            } ${p.is_bankrupt ? "opacity-40" : ""}`}
          >
            {/* Header — click to expand */}
            <button
              className="w-full text-left px-3 py-2"
              onClick={() => setExpandedId(isExpanded ? null : p.player_id)}
            >
              <div className="flex items-center gap-2">
                <div
                  className="w-3 h-3 rounded-full flex-shrink-0"
                  style={{ backgroundColor: TOKEN_COLORS[p.token] ?? "#888" }}
                />
                <span className="font-semibold text-sm truncate">{p.name}</span>
                {p.player_id === myPlayerId && (
                  <span className="text-xs text-blue-400 flex-shrink-0">(you)</span>
                )}
                <span className="ml-auto text-slate-500 text-xs">{isExpanded ? "▲" : "▼"}</span>
              </div>
              <div className="flex items-center gap-2 mt-0.5">
                <span className="text-green-400 font-mono text-sm">${p.cash.toLocaleString()}</span>
                <span className="text-slate-500 text-xs">·</span>
                <span className="text-slate-400 text-xs">{p.properties.length} props</span>
                {p.in_jail && <span className="text-yellow-400 text-xs">· Jail</span>}
                {p.get_out_of_jail_cards > 0 && (
                  <span className="text-green-400 text-xs">· 🎫{p.get_out_of_jail_cards}</span>
                )}
              </div>
              {p.is_bankrupt && <div className="text-xs text-red-400 font-bold mt-0.5">BANKRUPT</div>}
            </button>

            {/* Expanded property list */}
            {isExpanded && (
              <div className="border-t border-slate-600 px-3 py-2">
                {ownedSpaces.length === 0 ? (
                  <p className="text-xs text-slate-500 italic">No properties</p>
                ) : (
                  <div className="space-y-0.5">
                    {ownedSpaces.map((s) => (
                      <PropertyRow key={s.position} space={s} />
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
