"""WebSocket endpoint for real-time ticket chat."""

import jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import decode_token
from database.database import database
from repositories import user_repository
from services import ticket_service
from services.ws_manager import manager

router = APIRouter(tags=["ws"])


async def _authenticate_ws(websocket: WebSocket, session: AsyncSession):
    """Authenticate websocket via ?token=... or Authorization header."""
    token = websocket.query_params.get("token")
    if not token:
        auth = websocket.headers.get("authorization", "")
        if auth.lower().startswith("bearer "):
            token = auth.split(" ", 1)[1].strip()
    if not token:
        await websocket.close(code=4401)
        return None

    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        await websocket.close(code=4401)
        return None

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        await websocket.close(code=4401)
        return None

    user = await user_repository.get(session, user_id)
    if user is None:
        await websocket.close(code=4401)
        return None
    return user


@router.websocket("/ws/tickets/{ticket_id}")
async def ticket_ws(websocket: WebSocket, ticket_id: int) -> None:
    # Use a dedicated session for auth + access checks.
    async with database.session_factory() as session:
        user = await _authenticate_ws(websocket, session)
        if user is None:
            return
        try:
            ticket = await ticket_service.get_ticket_or_404(session, ticket_id)
            ticket_service.ensure_ticket_access(ticket, user)
        except Exception:
            await websocket.close(code=4403)
            return

    await manager.connect(ticket_id, websocket)
    try:
        # Keep connection alive; we don't accept client-sent chat payloads over WS in this MVP.
        # (Messages are created via REST to keep validation/authorization in one place.)
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ticket_id, websocket)
    except Exception:
        manager.disconnect(ticket_id, websocket)
        try:
            await websocket.close()
        except Exception:
            pass
