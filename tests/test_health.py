import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from study_cards.main import app


@pytest.mark.asyncio
async def test_health_and_offline_generation() -> None:
    async with LifespanManager(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            health = await client.get("/health")
            generated = await client.post(
                "/api/v1/decks",
                json={
                    "title": "Spark joins",
                    "source_text": (
                        "A broadcast join sends a small table to every executor. "
                        "A sort-merge join shuffles and sorts both sides."
                    ),
                    "card_count": 2,
                },
            )

    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    assert generated.status_code == 201
    assert generated.json()["title"] == "Spark joins"
    assert len(generated.json()["cards"]) == 2
