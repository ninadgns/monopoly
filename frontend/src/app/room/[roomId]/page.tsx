"use client";
import { useEffect, useState } from "react";
import { useParams, useSearchParams } from "next/navigation";
import { useWebSocket } from "@/hooks/useWebSocket";
import { useGameStore } from "@/store/gameStore";
import { useUIStore } from "@/store/uiStore";
import { Board } from "@/components/board/Board";
import { CenterPanel } from "@/components/center/CenterPanel";
import { PlayerList } from "@/components/sidebar/PlayerList";
import { LobbyRoom } from "@/components/lobby/LobbyRoom";
import { AuctionModal } from "@/components/modals/AuctionModal";
import { TradeModal } from "@/components/modals/TradeModal";
import { MortgageModal } from "@/components/modals/MortgageModal";
import { BuildModal } from "@/components/modals/BuildModal";
import { PropertyDeedModal } from "@/components/modals/PropertyDeedModal";
import { CardReveal } from "@/components/center/CardReveal";
import { ToastContainer } from "@/components/ui/ToastContainer";
import type { RoomState } from "@/types/game";

export default function RoomPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const roomId = params.roomId as string;
  const playerName = searchParams.get("name") ?? "Anonymous";

  const { state } = useGameStore();
  const { activeModal } = useUIStore();
  const [room, setRoom] = useState<RoomState | null>(null);

  const { send } = useWebSocket({
    roomId,
    playerName,
    onRoomUpdate: setRoom,
  });

  const isPlaying = room?.phase === "playing" && state;

  return (
    <main className="min-h-screen bg-slate-900 text-white">
      {!isPlaying ? (
        <LobbyRoom room={room} send={send} playerName={playerName} />
      ) : (
        <div className="flex h-screen overflow-hidden">
          {/* Sidebar */}
          <div className="w-64 flex-shrink-0 bg-slate-800 border-r border-slate-700 overflow-y-auto">
            <PlayerList players={state.players} currentPlayerId={state.players[state.current_player_index]?.player_id} />
          </div>

          {/* Board */}
          <div className="flex-1 flex items-center justify-center p-4 overflow-auto">
            <div className="relative">
              <Board state={state} />
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                <div className="pointer-events-auto">
                  <CenterPanel state={state} send={send} />
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Modals */}
      {activeModal === "auction" && <AuctionModal send={send} />}
      {activeModal === "trade" && <TradeModal send={send} />}
      {activeModal === "mortgage" && <MortgageModal send={send} />}
      {activeModal === "build" && <BuildModal send={send} />}
      {activeModal === "card" && <CardReveal />}
      {activeModal === "deed" && <PropertyDeedModal />}
      <ToastContainer />
    </main>
  );
}
