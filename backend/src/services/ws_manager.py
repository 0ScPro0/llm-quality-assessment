"""WebSocket connection manager for ticket chat rooms."""

from collections import defaultdict

from fastapi import WebSocket


class TicketConnectionManager:
    def __init__(self) -> None:
        self._rooms: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, ticket_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[ticket_id].add(websocket)

    def disconnect(self, ticket_id: int, websocket: WebSocket) -> None:
        room = self._rooms.get(ticket_id)
        if not room:
            return
        room.discard(websocket)
        if not room:
            self._rooms.pop(ticket_id, None)

    async def broadcast(self, ticket_id: int, payload: dict) -> None:
        room = list(self._rooms.get(ticket_id, set()))
        stale: list[WebSocket] = []
        for ws in room:
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(ticket_id, ws)


manager = TicketConnectionManager()
