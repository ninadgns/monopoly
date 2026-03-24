"use client";
import type { RoomState } from "@/types/game";
import type { ClientMessage } from "@/types/ws";
import { useGameStore } from "@/store/gameStore";

interface Props {
  room: RoomState | null;
  send: (msg: ClientMessage) => void;
  playerName: string;
}

export function LobbyRoom({ room, send, playerName }: Props) {
  const { myPlayerId } = useGameStore();
  const isHost = room?.host_id === myPlayerId;

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="w-full max-w-lg bg-slate-800 rounded-xl p-8">
        <h1 className="text-3xl font-bold text-yellow-400 mb-2">
          {room?.room_name ?? "Connecting..."}
        </h1>
        <p className="text-slate-400 mb-6">Room ID: <span className="font-mono text-white">{room?.room_id}</span></p>

        <div className="space-y-2 mb-8">
          <h2 className="text-lg font-semibold text-slate-300">Players ({room?.players.length ?? 0}/{room?.max_players ?? 6})</h2>
          {room?.players.map((p) => (
            <div key={p.player_id} className="flex items-center gap-3 bg-slate-700 rounded-lg px-4 py-2">
              <div
                className="w-4 h-4 rounded-full"
                style={{ backgroundColor: `var(--token-${p.token}, #888)` }}
              />
              <span className="font-medium">{p.name}</span>
              {p.player_id === room.host_id && (
                <span className="ml-auto text-xs text-yellow-400 font-bold">HOST</span>
              )}
            </div>
          ))}
        </div>

        {!room && (
          <p className="text-slate-400 text-center">Connecting to room...</p>
        )}

        {room && isHost && (
          <button
            onClick={() => send({ action: "start_game" })}
            disabled={(room.players.length ?? 0) < 2}
            className="w-full py-3 bg-yellow-500 hover:bg-yellow-400 text-black font-bold rounded-lg transition disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Start Game {(room.players.length ?? 0) < 2 ? "(Need 2+ players)" : ""}
          </button>
        )}

        {room && !isHost && (
          <p className="text-center text-slate-400">Waiting for host to start the game...</p>
        )}
      </div>
    </div>
  );
}
