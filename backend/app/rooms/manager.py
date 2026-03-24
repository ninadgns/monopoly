import uuid
from app.models.game import RoomState, RoomPhase
from app.models.player import PlayerState
from app.engine.game import GameEngine
from app import persistence


class RoomManager:
    def __init__(self):
        self._rooms: dict[str, RoomState] = {}
        self._engines: dict[str, GameEngine] = {}
        self._tokens = ["red", "blue", "green", "yellow", "purple", "orange"]
        self._restore_all()

    # ── Persistence ────────────────────────────────────────────────────────────

    def _restore_all(self):
        for saved in persistence.load_all_rooms():
            try:
                room = RoomState.model_validate(saved["room"])
                self._rooms[room.room_id] = room
                if saved.get("engine_save"):
                    engine = GameEngine.restore_from_save(saved["engine_save"])
                    self._engines[room.room_id] = engine
                    room.game = engine.game_state  # keep reference in sync
            except Exception as e:
                rid = saved.get("room", {}).get("room_id", "?")
                print(f"[persistence] Failed to restore room {rid}: {e}")

    def save(self, room_id: str):
        room = self._rooms.get(room_id)
        if not room:
            return
        engine = self._engines.get(room_id)
        if engine:
            room.game = engine.game_state
        data = {
            "room": room.model_dump(),
            "engine_save": engine.get_save_state() if engine else None,
        }
        persistence.save_room(room_id, data)

    # ── Room lifecycle ─────────────────────────────────────────────────────────

    def create_room(self, room_name: str, host_name: str) -> tuple[RoomState, str]:
        room_id = str(uuid.uuid4())[:8]
        player_id = str(uuid.uuid4())
        player = PlayerState(
            player_id=player_id,
            name=host_name,
            token=self._tokens[0],
        )
        room = RoomState(
            room_id=room_id,
            room_name=room_name,
            host_id=player_id,
            players=[player],
        )
        self._rooms[room_id] = room
        self.save(room_id)
        return room, player_id

    def get_room(self, room_id: str) -> RoomState | None:
        return self._rooms.get(room_id)

    def join_room(self, room_id: str, player_name: str) -> tuple[RoomState | None, str, str]:
        room = self._rooms.get(room_id)
        if not room:
            return None, "", "Room not found"
        if room.phase != RoomPhase.LOBBY:
            return None, "", "Game already in progress"
        if len(room.players) >= room.max_players:
            return None, "", "Room is full"

        player_id = str(uuid.uuid4())
        token = self._tokens[len(room.players) % len(self._tokens)]
        player = PlayerState(
            player_id=player_id,
            name=player_name,
            token=token,
        )
        room.players.append(player)
        self.save(room_id)
        return room, player_id, ""

    def remove_player(self, room_id: str, player_id: str) -> bool:
        room = self._rooms.get(room_id)
        if not room:
            return False
        room.players = [p for p in room.players if p.player_id != player_id]
        if not room.players:
            del self._rooms[room_id]
            self._engines.pop(room_id, None)
            persistence.delete_room(room_id)
        else:
            self.save(room_id)
        return True

    def start_game(self, room_id: str, host_id: str) -> tuple[GameEngine | None, str]:
        room = self._rooms.get(room_id)
        if not room:
            return None, "Room not found"
        if room.host_id != host_id:
            return None, "Only host can start game"
        if len(room.players) < 2:
            return None, "Need at least 2 players"
        if room.phase != RoomPhase.LOBBY:
            return None, "Game already started"

        game_id = str(uuid.uuid4())
        engine = GameEngine(game_id, list(room.players))
        self._engines[room_id] = engine
        room.phase = RoomPhase.PLAYING
        room.game = engine.game_state
        self.save(room_id)
        return engine, ""

    def get_engine(self, room_id: str) -> GameEngine | None:
        return self._engines.get(room_id)

    def list_rooms(self) -> list[RoomState]:
        return list(self._rooms.values())
