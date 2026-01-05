# __tests__/test_metrics.py
import pytest
import httpx
from src.api.app import app
from httpx import AsyncClient, ASGITransport

@pytest.mark.asyncio
async def test_metrics_endpoint() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/metrics")
        assert response.status_code == 200, "Expected status code 200 for /metrics endpoint."
        content = response.text
        # Sprawdź, czy odpowiedź zawiera przykładową metrykę (np. python_gc_objects_collected_total)
        assert "python_gc_objects_collected_total" in content, "Expected metric not found in /metrics endpoint."
