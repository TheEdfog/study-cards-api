import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from study_cards.database import SessionFactory
from study_cards.main import app
from study_cards.models import Card, Deck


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


@pytest.mark.asyncio
async def test_due_queue_excludes_card_after_successful_review() -> None:
    async with LifespanManager(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            generated = await client.post(
                "/api/v1/decks",
                json={
                    "title": "Data quality",
                    "source_text": (
                        "A uniqueness check detects duplicate business keys. "
                        "A completeness check detects missing required values."
                    ),
                    "card_count": 2,
                },
            )
            deck = generated.json()

            due_before_review = await client.get(f"/api/v1/decks/{deck['id']}/due-cards")
            reviewed_card_id = due_before_review.json()[0]["id"]
            reviewed = await client.post(
                f"/api/v1/cards/{reviewed_card_id}/review",
                json={"quality": 5},
            )
            due_after_review = await client.get(f"/api/v1/decks/{deck['id']}/due-cards")

    assert due_before_review.status_code == 200
    assert len(due_before_review.json()) == 2
    assert reviewed.status_code == 200
    assert [card["id"] for card in due_after_review.json()] == [
        card["id"] for card in due_before_review.json() if card["id"] != reviewed_card_id
    ]


@pytest.mark.asyncio
async def test_due_queue_includes_legacy_card_without_progress() -> None:
    async with LifespanManager(app):
        async with SessionFactory() as session:
            deck = Deck(title="Legacy deck", source_sha256="0" * 64)
            deck.cards = [Card(question="Legacy question", answer="Legacy answer")]
            session.add(deck)
            await session.commit()
            deck_id = deck.id

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get(f"/api/v1/decks/{deck_id}/due-cards")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["progress"] is None
