"""Health endpoint tests."""

from unittest.mock import AsyncMock, patch

from fastapi import status
from fastapi.testclient import TestClient


class TestHealth:
    def test_health_neo4j_disconnected(self, client: TestClient) -> None:
        """Health returns degraded when Neo4j is not connected."""
        with patch(
            "power_graph.main.check_connectivity", new_callable=AsyncMock, return_value=False
        ):
            response = client.get("/health")
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "degraded"
            assert data["neo4j"] == "disconnected"

    def test_health_neo4j_connected(self, client: TestClient) -> None:
        """Health returns healthy when Neo4j is connected."""
        with patch(
            "power_graph.main.check_connectivity", new_callable=AsyncMock, return_value=True
        ):
            response = client.get("/health")
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "healthy"
            assert data["neo4j"] == "connected"


class TestDocs:
    def test_openapi(self, client: TestClient) -> None:
        """OpenAPI schema is available."""
        response = client.get("/openapi.json")
        assert response.status_code == status.HTTP_200_OK
        schema = response.json()
        assert schema["info"]["title"] == "power-graph"
