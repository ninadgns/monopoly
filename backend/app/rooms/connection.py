from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        # room_id -> {player_id: websocket}
        self._connections: dict[str, dict[str, WebSocket]] = {}

    def connect(self, room_id: str, player_id: str, websocket: WebSocket):
        if room_id not in self._connections:
            self._connections[room_id] = {}
        self._connections[room_id][player_id] = websocket

    def disconnect(self, room_id: str, player_id: str):
        if room_id in self._connections:
            self._connections[room_id].pop(player_id, None)
            if not self._connections[room_id]:
                del self._connections[room_id]

    async def send_to_player(self, room_id: str, player_id: str, message: dict):
        ws = self._connections.get(room_id, {}).get(player_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                pass

    async def broadcast(self, room_id: str, message: dict):
        conns = self._connections.get(room_id, {})
        for player_id, ws in list(conns.items()):
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(room_id, player_id)

    def get_connected_players(self, room_id: str) -> list[str]:
        return list(self._connections.get(room_id, {}).keys())
