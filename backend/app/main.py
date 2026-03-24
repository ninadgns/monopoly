import json
import asyncio
from typing import Any
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError

from app.config import settings
from app.rooms.manager import RoomManager
from app.rooms.connection import ConnectionManager
from app.models.messages import ClientMessage
from app.engine.game import GameEngine

app = FastAPI(title="Monopoly Game API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

room_manager = RoomManager()
connection_manager = ConnectionManager()


class CreateRoomRequest(BaseModel):
    room_name: str
    host_name: str


class CreateRoomResponse(BaseModel):
    room_id: str
    room_name: str
    player_id: str


@app.post("/rooms", response_model=CreateRoomResponse)
async def create_room(req: CreateRoomRequest):
    room, player_id = room_manager.create_room(req.room_name, req.host_name)
    return CreateRoomResponse(room_id=room.room_id, room_name=room.room_name, player_id=player_id)


@app.get("/rooms/{room_id}")
async def get_room(room_id: str):
    room = room_manager.get_room(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room.model_dump()


@app.get("/rooms")
async def list_rooms():
    return [r.model_dump() for r in room_manager.list_rooms()]


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    await websocket.accept()
    player_id = None

    async def broadcast_state():
        engine = room_manager.get_engine(room_id)
        room = room_manager.get_room(room_id)
        if engine:
            state = engine.game_state.model_dump()
            await connection_manager.broadcast(room_id, {"event": "state_sync", "state": state})
        elif room:
            await connection_manager.broadcast(room_id, {"event": "room_updated", "room": room.model_dump()})

    def sync_event_handler(event: dict):
        asyncio.create_task(connection_manager.broadcast(room_id, event))

    try:
        while True:
            data = await websocket.receive_text()
            try:
                raw = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({"event": "error", "code": "invalid_json", "message": "Invalid JSON"})
                continue

            action = raw.get("action")

            # Handle join_room specially (need to register player)
            if action == "join_room":
                if player_id:
                    await websocket.send_json({"event": "error", "code": "already_joined", "message": "Already in room"})
                    continue

                player_name = raw.get("player_name", "Anonymous")
                token = raw.get("token", "red")

                room = room_manager.get_room(room_id)
                if not room:
                    await websocket.send_json({"event": "error", "code": "room_not_found", "message": "Room not found"})
                    continue

                # Check if this is a reconnect (player already in room)
                existing_player = next((p for p in room.players if p.name == player_name), None)
                if existing_player:
                    player_id = existing_player.player_id
                else:
                    room, player_id, err = room_manager.join_room(room_id, player_name)
                    if err:
                        await websocket.send_json({"event": "error", "code": "join_failed", "message": err})
                        continue

                connection_manager.connect(room_id, player_id, websocket)
                room = room_manager.get_room(room_id)

                await websocket.send_json({
                    "event": "room_joined",
                    "player_id": player_id,
                    "room": room.model_dump(),
                })

                # Notify others
                await connection_manager.broadcast(room_id, {
                    "event": "player_joined",
                    "player": next(p.model_dump() for p in room.players if p.player_id == player_id),
                })

                # If game is in progress, register event handler (needed after restart)
                # and send current state to the reconnecting player
                engine = room_manager.get_engine(room_id)
                if engine:
                    if not engine._event_handlers:
                        engine.add_event_handler(sync_event_handler)
                    await websocket.send_json({
                        "event": "state_sync",
                        "state": engine.game_state.model_dump(),
                    })
                continue

            if not player_id:
                await websocket.send_json({"event": "error", "code": "not_joined", "message": "Must join room first"})
                continue

            # Handle game actions
            room = room_manager.get_room(room_id)
            if not room:
                await websocket.send_json({"event": "error", "code": "room_not_found", "message": "Room not found"})
                continue

            if action == "start_game":
                engine, err = room_manager.start_game(room_id, player_id)
                if err:
                    await websocket.send_json({"event": "error", "code": "start_failed", "message": err})
                    continue
                engine.add_event_handler(sync_event_handler)
                state = engine.game_state.model_dump()
                await connection_manager.broadcast(room_id, {"event": "game_started", "state": state})
                continue

            engine = room_manager.get_engine(room_id)
            if not engine:
                await websocket.send_json({"event": "error", "code": "no_game", "message": "No game in progress"})
                continue

            # Dispatch game actions
            success, msg = await _dispatch_action(engine, player_id, raw)
            if not success:
                await websocket.send_json({"event": "error", "code": "action_failed", "message": msg})
            else:
                await broadcast_state()
                room_manager.save(room_id)

    except WebSocketDisconnect:
        if player_id:
            connection_manager.disconnect(room_id, player_id)
            await connection_manager.broadcast(room_id, {
                "event": "player_left",
                "player_id": player_id,
            })
    except Exception as e:
        if player_id:
            connection_manager.disconnect(room_id, player_id)


async def _dispatch_action(engine: GameEngine, player_id: str, raw: dict) -> tuple[bool, str]:
    action = raw.get("action")

    dispatch = {
        "roll_dice": lambda: engine.roll_dice(player_id),
        "buy_property": lambda: engine.buy_property(player_id),
        "decline_property": lambda: engine.decline_property(player_id),
        "end_turn": lambda: engine.end_turn(player_id),
        "auction_bid": lambda: engine.auction_bid(player_id, raw.get("amount", 0)),
        "auction_pass": lambda: engine.auction_pass(player_id),
        "mortgage": lambda: engine.mortgage(player_id, raw.get("position")),
        "unmortgage": lambda: engine.unmortgage(player_id, raw.get("position")),
        "build_house": lambda: engine.build_house(player_id, raw.get("position"), raw.get("quantity", 1)),
        "sell_house": lambda: engine.sell_house(player_id, raw.get("position"), raw.get("quantity", 1)),
        "income_tax_choice": lambda: engine.income_tax_choice(player_id, raw.get("choice")),
        "jail_decision": lambda: engine.jail_decision(player_id, raw.get("choice")),
        "propose_trade": lambda: engine.propose_trade(
            player_id, raw.get("target_player_id"), raw.get("offer_cash", 0),
            raw.get("offer_properties", []), raw.get("request_cash", 0),
            raw.get("request_properties", [])),
        "accept_trade": lambda: engine.accept_trade(player_id, raw.get("trade_id")),
        "reject_trade": lambda: engine.reject_trade(player_id, raw.get("trade_id")),
    }

    handler = dispatch.get(action)
    if not handler:
        return False, f"Unknown action: {action}"

    return handler()
