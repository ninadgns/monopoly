import type { GameState } from "@/types/game";
import type { ClientMessage } from "@/types/ws";
import { useGameStore } from "@/store/gameStore";
import { useUIStore } from "@/store/uiStore";
import { DiceDisplay } from "./DiceDisplay";
import { TurnIndicator } from "./TurnIndicator";
import { ActionButtons } from "./ActionButtons";

interface Props {
  state: GameState;
  send: (msg: ClientMessage) => void;
}

export function CenterPanel({ state, send }: Props) {
  const { myPlayerId } = useGameStore();
  const { rollingDice } = useUIStore();
  const currentPlayer = state.players[state.current_player_index];
  const isMyTurn = currentPlayer?.player_id === myPlayerId;

  return (
    <div className="bg-slate-800/90 backdrop-blur rounded-xl p-4 shadow-xl w-40 space-y-3">
      <TurnIndicator
        currentPlayer={currentPlayer}
        phase={state.phase}
        isMyTurn={isMyTurn}
      />
      <DiceDisplay dice={state.dice} rolling={rollingDice} />
      <ActionButtons state={state} send={send} />
    </div>
  );
}
