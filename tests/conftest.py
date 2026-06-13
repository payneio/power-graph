"""Pytest fixtures for power-graph tests."""

from collections.abc import AsyncGenerator, Generator
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from power_graph import config
from power_graph.main import app


@pytest.fixture
def temp_data_dir(tmp_path: Path) -> Generator[Path, None, None]:
    """Create a temporary data directory for tests."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    original_data_dir = config.settings.data_dir
    config.settings.data_dir = data_dir

    yield data_dir

    config.settings.data_dir = original_data_dir


@pytest.fixture
def mock_driver() -> Generator[MagicMock, None, None]:
    """Mock the Neo4j driver for tests that don't need a real database."""
    mock = MagicMock()
    mock.verify_connectivity = AsyncMock(return_value=None)
    mock.close = AsyncMock()

    with patch("power_graph.graph.driver._driver", mock):
        yield mock


@pytest.fixture
def client(temp_data_dir: Path) -> Generator[TestClient, None, None]:
    """Create a test client with mocked Neo4j."""
    # Patch the lifespan to skip Neo4j initialization
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def mock_lifespan(app_: object) -> AsyncGenerator[None, None]:
        config.settings.ensure_data_dir()
        yield

    original_lifespan = app.router.lifespan_context
    app.router.lifespan_context = mock_lifespan

    with TestClient(app) as test_client:
        yield test_client

    app.router.lifespan_context = original_lifespan
