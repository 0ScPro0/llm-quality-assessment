"""FastAPI application entry point.

Wires up the database lifecycle (migrations on startup, engine disposal on
shutdown) and CORS, then serves the app via uvicorn.
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Allow both `python src/main.py` and `uvicorn main:app` from backend/.
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from core.config import settings  # noqa: E402
from database.database import database  # noqa: E402
from middlewares import add_middlewares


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


if __name__ == "__main__":
    # Development entry point; production runs `uvicorn main:app` directly.
    uvicorn.run(
        app="main:app",
        host=settings.server.host,
        port=settings.server.port,
        reload=settings.server.reload,
    )
