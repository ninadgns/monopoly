"use client";
import { useUIStore } from "@/store/uiStore";
import { TOKEN_COLORS } from "@/lib/boardData";
import type { PlayerState } from "@/types/game";

// Board pixel dimensions (must match Board.tsx)
const CORNER = 88;
const SHORT  = 56;

function colCenter(col: number): number {
  if (col === 0)  return CORNER / 2;
  if (col === 10) return CORNER + 9 * SHORT + CORNER / 2;
  return CORNER + (col - 1) * SHORT + SHORT / 2;
}

function getSpaceCenter(pos: number): { x: number; y: number } {
  let col: number, row: number;
  if (pos <= 10) {
    // Bottom row: pos 0 at far right (col 10), pos 10 at far left (col 0)
    col = 10 - pos;
    row = 10;
  } else if (pos <= 19) {
    // Left column: pos 11 bottom (row 9), pos 19 top (row 1)
    col = 0;
    row = 20 - pos;
  } else if (pos <= 30) {
    // Top row: pos 20 left (col 0), pos 30 right (col 10)
    col = pos - 20;
    row = 0;
  } else {
    // Right column: pos 31 top (row 1), pos 39 bottom (row 9)
    col = 10;
    row = pos - 30;
  }
  return { x: colCenter(col), y: colCenter(row) };
}

const TOKEN_SIZE = 20; // px (matches w-5 h-5 = 20px)
const TOKEN_SPACING = 14; // horizontal offset between stacked tokens

interface Props {
  players: PlayerState[];
}

export function AnimatedTokensLayer({ players }: Props) {
  const { playerDisplayPositions } = useUIStore();
  const activePlayers = players.filter((p) => !p.is_bankrupt);

  // Group players by their current display position
  const byPos = new Map<number, PlayerState[]>();
  for (const p of activePlayers) {
    const dp = playerDisplayPositions[p.player_id] ?? p.position;
    if (!byPos.has(dp)) byPos.set(dp, []);
    byPos.get(dp)!.push(p);
  }

  return (
    <div className="absolute inset-0 pointer-events-none" style={{ zIndex: 20 }}>
      {activePlayers.map((player) => {
        const displayPos = playerDisplayPositions[player.player_id] ?? player.position;
        const { x, y } = getSpaceCenter(displayPos);
        const group = byPos.get(displayPos) ?? [player];
        const idx   = group.indexOf(player);
        const count = group.length;
        const offsetX = (idx - (count - 1) / 2) * TOKEN_SPACING;

        const color = TOKEN_COLORS[player.token] ?? "#888";
        const initials = player.name.slice(0, 2).toUpperCase();

        return (
          <div
            key={player.player_id}
            title={player.name}
            style={{
              position: "absolute",
              left:  x + offsetX - TOKEN_SIZE / 2,
              top:   y           - TOKEN_SIZE / 2,
              width:  TOKEN_SIZE,
              height: TOKEN_SIZE,
              transition: "left 0.18s ease, top 0.18s ease",
              backgroundColor: color,
              borderRadius: "50%",
              border: "2px solid white",
              boxShadow: "0 2px 4px rgba(0,0,0,0.5)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "white",
              fontSize: 8,
              fontWeight: "bold",
            }}
          >
            {initials}
          </div>
        );
      })}
    </div>
  );
}
