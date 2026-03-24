import type { PlayerState, TurnPhase } from "@/types/game";
import { TOKEN_COLORS } from "@/lib/boardData";

interface Props {
  currentPlayer: PlayerState;
  phase: TurnPhase;
  isMyTurn: boolean;
}

const PHASE_LABELS: Partial<Record<TurnPhase, string>> = {
  WAITING_FOR_ROLL: "Roll Dice",
  IN_JAIL_DECISION: "In Jail",
  AWAITING_BUY: "Buy Property?",
  FREE_ACTION: "Free Action",
  AUCTION_RUNNING: "Auction",
  TRADE_PENDING: "Trade Pending",
  GAME_OVER: "Game Over",
};

export function TurnIndicator({ currentPlayer, phase, isMyTurn }: Props) {
  const color = TOKEN_COLORS[currentPlayer.token] ?? "#888";

  return (
    <div className="text-center space-y-1">
      <div className="flex items-center justify-center gap-2">
        <div className="w-3 h-3 rounded-full" style={{ backgroundColor: color }} />
        <span className="font-semibold text-sm">
          {isMyTurn ? "Your turn" : `${currentPlayer.name}'s turn`}
        </span>
      </div>
      <div className="text-xs text-slate-400">{PHASE_LABELS[phase] ?? phase}</div>
    </div>
  );
}
