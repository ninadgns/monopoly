"use client";
import { useEffect, useRef, useCallback } from "react";
import { useGameStore } from "@/store/gameStore";
import { useUIStore } from "@/store/uiStore";
import { BOARD_SPACES } from "@/lib/boardData";
import type { ClientMessage, ServerEvent } from "@/types/ws";
import type { RoomState } from "@/types/game";

const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000";

interface UseWebSocketOptions {
  roomId: string;
  playerName: string;
  onRoomUpdate?: (room: RoomState) => void;
}

export function useWebSocket({ roomId, playerName, onRoomUpdate }: UseWebSocketOptions) {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const { applyStateSync, setPlayerId } = useGameStore();
  const { addToast, openModal, closeModal, setLastCard, setPendingTrade, setAuctionState } = useUIStore();

  const getPlayerName = useCallback((playerId: string) => {
    const { state } = useGameStore.getState();
    return state?.players.find((p) => p.player_id === playerId)?.name ?? "Someone";
  }, []);

  const getSpaceName = useCallback((position: number) => {
    return BOARD_SPACES.find((s) => s.position === position)?.name ?? `Space ${position}`;
  }, []);

  const send = useCallback((msg: ClientMessage) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(msg));
    }
  }, []);

  const handleEvent = useCallback(
    (event: ServerEvent) => {
      switch (event.event) {
        case "room_joined":
          setPlayerId(event.player_id);
          onRoomUpdate?.(event.room);
          break;
        case "game_started": {
          applyStateSync(event.state);
          addToast("Game started!", "success");
          const firstPlayer = event.state.players[event.state.current_player_index];
          const { myPlayerId: myId } = useGameStore.getState();
          if (firstPlayer?.player_id === myId) {
            addToast("You go first! Roll the dice.", "info");
          } else {
            addToast(`${firstPlayer?.name ?? "Someone"} goes first.`, "info");
          }
          break;
        }
        case "state_sync": {
          applyStateSync(event.state);
          // Close phase-specific modals that are no longer valid
          const { activeModal } = useUIStore.getState();
          const phase = event.state.phase;
          if (
            (activeModal === "build" || activeModal === "mortgage") &&
            phase !== "FREE_ACTION"
          ) {
            closeModal();
          }
          if (activeModal === "trade" && !event.state.pending_trade) {
            closeModal();
          }
          break;
        }
        case "room_updated":
          onRoomUpdate?.(event.room);
          break;
        case "player_joined":
          addToast(`${event.player.name} joined the room`, "info");
          break;
        case "player_left":
          addToast(`A player left`, "warning");
          break;
        case "dice_rolled": {
          const { myPlayerId: myId2 } = useGameStore.getState();
          const total = event.die1 + event.die2;
          if (event.player_id === myId2) {
            const msg = event.is_doubles
              ? `You rolled doubles (${event.die1}+${event.die2}=${total})! Roll again.`
              : `You rolled ${event.die1}+${event.die2}=${total}.`;
            addToast(msg, "info");
          }
          break;
        }
        case "player_moved": {
          const STEP_MS = 200;
          const { from_pos, to_pos, player_id: movedId } = event;

          // Build forward path (mod 40)
          const path: number[] = [];
          let cur = from_pos;
          while (cur !== to_pos) {
            cur = (cur + 1) % 40;
            path.push(cur);
            if (path.length >= 40) break; // safety
          }

          const { setPlayerDisplayPosition, clearPlayerDisplayPosition } = useUIStore.getState();

          if (path.length > 0 && path.length <= 13) {
            // Normal move: animate step by step
            path.forEach((pos, i) => {
              setTimeout(() => setPlayerDisplayPosition(movedId, pos), i * STEP_MS);
            });
            setTimeout(() => clearPlayerDisplayPosition(movedId), path.length * STEP_MS + 50);
          } else if (path.length > 13) {
            // Teleport (Go to Jail, card move, etc.): brief flash then land
            setPlayerDisplayPosition(movedId, to_pos);
            setTimeout(() => clearPlayerDisplayPosition(movedId), 350);
          }

          if (event.passed_go) {
            const { myPlayerId: myId3 } = useGameStore.getState();
            if (movedId === myId3) {
              addToast("You passed GO! Collect $200 🎉", "success");
            } else {
              addToast(`${getPlayerName(movedId)} passed GO.`, "info");
            }
          }
          break;
        }
        case "phase_changed": {
          const { myPlayerId: myIdPhase } = useGameStore.getState();
          if (
            event.current_player_id === myIdPhase &&
            (event.phase === "WAITING_FOR_ROLL" || event.phase === "IN_JAIL_DECISION")
          ) {
            addToast("It's your turn!", "success");
          }
          break;
        }
        case "card_drawn":
          setLastCard({ deck: event.deck, card_text: event.card_text, effect: event.effect, player_id: event.player_id, player_name: event.player_name });
          openModal("card");
          break;
        case "auction_updated":
          setAuctionState(event.auction);
          openModal("auction");
          break;
        case "trade_proposed":
          setPendingTrade(event.trade);
          openModal("trade");
          break;
        case "rent_collected": {
          const { myPlayerId: myId4 } = useGameStore.getState();
          const spaceName = getSpaceName(event.position);
          if (event.payer_id === myId4) {
            addToast(`You paid $${event.amount} rent on ${spaceName} to ${getPlayerName(event.owner_id)}.`, "warning");
          } else if (event.owner_id === myId4) {
            addToast(`You collected $${event.amount} rent on ${spaceName} from ${getPlayerName(event.payer_id)}! 💰`, "success");
          } else {
            addToast(`${getPlayerName(event.payer_id)} paid $${event.amount} rent to ${getPlayerName(event.owner_id)}.`, "info");
          }
          break;
        }
        case "property_purchased": {
          const { myPlayerId: myId5 } = useGameStore.getState();
          const spaceName2 = getSpaceName(event.position);
          if (event.player_id === myId5) {
            addToast(`You purchased ${spaceName2} for $${event.price}! 🏠`, "success");
          } else {
            addToast(`${getPlayerName(event.player_id)} purchased ${spaceName2} for $${event.price}.`, "info");
          }
          break;
        }
        case "sent_to_jail": {
          const { myPlayerId: myId6 } = useGameStore.getState();
          if (event.player_id === myId6) {
            addToast("Go to Jail! Do not pass GO, do not collect $200. 🚔", "error");
          } else {
            addToast(`${getPlayerName(event.player_id)} was sent to Jail!`, "warning");
          }
          break;
        }
        case "tax_paid": {
          const { myPlayerId: myId7 } = useGameStore.getState();
          const taxLabel = event.tax_type === "income" ? "Income Tax" : "Luxury Tax";
          if (event.player_id === myId7) {
            addToast(`You paid $${event.amount} ${taxLabel}.`, "warning");
          } else {
            addToast(`${getPlayerName(event.player_id)} paid $${event.amount} ${taxLabel}.`, "info");
          }
          break;
        }
        case "player_bankrupt": {
          const name = getPlayerName(event.player_id);
          addToast(`${name} went bankrupt! 💸`, "error");
          break;
        }
        case "game_over":
          openModal("game_over");
          break;
        case "error":
          addToast(event.message, "error");
          break;
      }
    },
    [applyStateSync, setPlayerId, addToast, openModal, closeModal, setLastCard, setPendingTrade, setAuctionState, onRoomUpdate, getPlayerName, getSpaceName]
  );

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(`${WS_URL}/ws/${roomId}`);
    wsRef.current = ws;

    ws.onopen = () => {
      send({ action: "join_room", player_name: playerName, token: "red" });
    };

    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data) as ServerEvent;
        handleEvent(data);
      } catch {
        console.error("Failed to parse WS message", e.data);
      }
    };

    ws.onclose = () => {
      reconnectRef.current = setTimeout(connect, 2000);
    };

    ws.onerror = () => {
      ws.close();
    };
  }, [roomId, playerName, send, handleEvent]);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectRef.current) clearTimeout(reconnectRef.current);
      wsRef.current?.close();
    };
  }, [connect]);

  return { send };
}
