import type { GameState } from "@/types/game";
import { useGameStore } from "@/store/gameStore";
import { useUIStore } from "@/store/uiStore";
import type { ClientMessage } from "@/types/ws";

interface Props {
  state: GameState;
  send: (msg: ClientMessage) => void;
}

export function ActionButtons({ state, send }: Props) {
  const { myPlayerId } = useGameStore();
  const { openModal } = useUIStore();

  const currentPlayer = state.players[state.current_player_index];
  const isMyTurn = currentPlayer?.player_id === myPlayerId;
  const me = state.players.find((p) => p.player_id === myPlayerId);

  if (!isMyTurn) return null;

  return (
    <div className="flex flex-col gap-2">
      {(state.phase === "WAITING_FOR_ROLL" || state.phase === "IN_JAIL_DECISION") && !currentPlayer.in_jail && (
        <button
          onClick={() => send({ action: "roll_dice" })}
          className="px-4 py-2 bg-yellow-500 hover:bg-yellow-400 text-black font-bold rounded-lg transition"
        >
          Roll Dice
        </button>
      )}

      {state.phase === "IN_JAIL_DECISION" && currentPlayer.in_jail && (
        <div className="flex flex-col gap-1">
          <button
            onClick={() => send({ action: "jail_decision", choice: "roll" })}
            className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white font-semibold rounded-lg text-sm"
          >
            Roll for Doubles
          </button>
          <button
            onClick={() => send({ action: "jail_decision", choice: "pay_fine" })}
            disabled={(me?.cash ?? 0) < 50}
            className="px-3 py-1.5 bg-red-600 hover:bg-red-500 text-white font-semibold rounded-lg text-sm disabled:opacity-40"
          >
            Pay $50 Fine
          </button>
          {(me?.get_out_of_jail_cards ?? 0) > 0 && (
            <button
              onClick={() => send({ action: "jail_decision", choice: "use_card" })}
              className="px-3 py-1.5 bg-green-600 hover:bg-green-500 text-white font-semibold rounded-lg text-sm"
            >
              Use Card
            </button>
          )}
        </div>
      )}

      {state.phase === "AWAITING_BUY" && (() => {
        const space = state.board.find((s) => s.position === currentPlayer.position);
        return (
          <div className="flex flex-col gap-1">
            <p className="text-xs text-center text-slate-300">{space?.name} — ${space?.price}</p>
            <button
              onClick={() => send({ action: "buy_property" })}
              disabled={(me?.cash ?? 0) < (space?.price ?? 0)}
              className="px-3 py-1.5 bg-green-600 hover:bg-green-500 text-white font-bold rounded-lg disabled:opacity-40"
            >
              Buy ${space?.price}
            </button>
            <button
              onClick={() => send({ action: "decline_property" })}
              className="px-3 py-1.5 bg-slate-600 hover:bg-slate-500 text-white rounded-lg"
            >
              Auction
            </button>
          </div>
        );
      })()}

      {state.phase === "FREE_ACTION" && (
        <div className="flex flex-col gap-1">
          <button
            onClick={() => openModal("build")}
            className="px-3 py-1.5 bg-green-700 hover:bg-green-600 text-white rounded-lg text-sm"
          >
            Build / Sell
          </button>
          <button
            onClick={() => openModal("mortgage")}
            className="px-3 py-1.5 bg-orange-700 hover:bg-orange-600 text-white rounded-lg text-sm"
          >
            Mortgage
          </button>
          <button
            onClick={() => openModal("trade")}
            className="px-3 py-1.5 bg-purple-700 hover:bg-purple-600 text-white rounded-lg text-sm"
          >
            Trade
          </button>
          <button
            onClick={() => send({ action: "end_turn" })}
            className="px-4 py-2 bg-slate-600 hover:bg-slate-500 text-white font-bold rounded-lg"
          >
            End Turn
          </button>
        </div>
      )}
    </div>
  );
}
