import type { PlayerState } from "@/types/game";
import { TOKEN_COLORS } from "@/lib/boardData";

interface Props {
  player: PlayerState;
  index: number;
  total: number;
}

export function PlayerToken({ player, index, total }: Props) {
  const color = TOKEN_COLORS[player.token] ?? "#888";
  const initials = player.name.slice(0, 2).toUpperCase();

  return (
    <div
      title={player.name}
      className="w-5 h-5 rounded-full flex items-center justify-center text-white text-xs font-bold border-2 border-white shadow-md"
      style={{ backgroundColor: color, fontSize: "8px" }}
    >
      {initials}
    </div>
  );
}
