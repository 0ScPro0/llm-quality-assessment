"""FastAPI application entry point.

Wires up the database lifecycle (migrations on startup, engine disposal on
shutdown) and CORS, then serves the app via uvicorn.
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI

# Allow both `python src/main.py` and `uvicorn main:app` from backend/.
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from core.config import settings  # noqa: E402
from database.database import database  # noqa: E402
from middlewares import add_middlewares  # noqa: E402
from api.auth import router as auth_router  # noqa: E402
from api.tickets import router as tickets_router  # noqa: E402
from api.messages import router as messages_router  # noqa: E402
from api.ws import router as ws_router  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run database on startup and dispose the engine on shutdown."""
    await database.startup()
    try:
        yield
    finally:
        await database.dispose()


app = FastAPI(title="LLMQualityAssessment", lifespan=lifespan)

# Add middlewares
add_middlewares(app)

# Routers (client-operator support system: auth, tickets, chat, realtime).
app.include_router(auth_router, prefix="/api")
app.include_router(tickets_router, prefix="/api")
app.include_router(messages_router, prefix="/api")
app.include_router(ws_router)


if __name__ == "__main__":
    # Development entry point; production runs `uvicorn main:app` directly.
    uvicorn.run(
        app="main:app",
        host=settings.server.host,
        port=settings.server.port,
        reload=settings.server.reload,
    )
