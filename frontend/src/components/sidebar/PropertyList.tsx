import type { PlayerState, BoardSpace } from "@/types/game";
import { COLOR_GROUP_COLORS } from "@/lib/boardData";

interface Props {
  player: PlayerState;
  board: BoardSpace[];
}

export function PropertyList({ player, board }: Props) {
  const ownedSpaces = board.filter((s) => s.owner_id === player.player_id);

  return (
    <div className="p-4">
      <h2 className="text-sm font-bold text-slate-400 uppercase tracking-wide mb-3">Properties</h2>
      <div className="space-y-1">
        {ownedSpaces.map((s) => (
          <div key={s.position} className="flex items-center gap-2 text-xs">
            {s.color_group && (
              <div
                className="w-2 h-2 rounded-full flex-shrink-0"
                style={{ backgroundColor: COLOR_GROUP_COLORS[s.color_group] }}
              />
            )}
            <span className={`truncate ${s.mortgaged ? "line-through text-slate-500" : "text-white"}`}>
              {s.name}
            </span>
            {(s.houses ?? 0) > 0 && (
              <span className="ml-auto text-green-400">
                {s.houses === 5 ? "H" : s.houses}
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
