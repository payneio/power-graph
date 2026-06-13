"""FastAPI application entry point."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from .config import settings
from .graph.driver import check_connectivity, close_driver, init_driver
from .graph.schema import ensure_schema
from .routes import router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize Neo4j driver and schema on startup, close on shutdown."""
    settings.ensure_data_dir()
    driver = await init_driver(
        settings.neo4j_uri,
        settings.neo4j_user,
        settings.neo4j_password,
    )
    try:
        await ensure_schema(driver)
        logger.info("Neo4j schema initialized")
    except Exception:
        logger.warning("Could not initialize schema — Neo4j may not be ready")
    yield
    await close_driver()


app = FastAPI(
    title="power-graph",
    description="Intelligence graph for tracking powerful people and their connections",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Health check with Neo4j connectivity."""
    neo4j_ok = await check_connectivity()
    if neo4j_ok:
        return {"status": "healthy", "neo4j": "connected"}
    return {"status": "degraded", "neo4j": "disconnected"}


def run() -> None:
    """Run the application with uvicorn."""
    uvicorn.run(
        "power_graph.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    run()
