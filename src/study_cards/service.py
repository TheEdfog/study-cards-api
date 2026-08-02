from __future__ import annotations

import hashlib
from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from study_cards.generation import CardGenerator
from study_cards.models import Card, Deck, Progress
from study_cards.scheduler import review


async def create_deck(
    session: AsyncSession, generator: CardGenerator, *, title: str, source: str, count: int
) -> Deck:
    generated = await generator.generate(source, count)
    deck = Deck(title=title, source_sha256=hashlib.sha256(source.encode()).hexdigest())
    deck.cards = [
        Card(question=card.question, answer=card.answer, progress=Progress())
        for card in generated.cards
    ]
    session.add(deck)
    await session.commit()
    return await get_deck(session, deck.id)


async def get_deck(session: AsyncSession, deck_id: int) -> Deck | None:
    result = await session.execute(
        select(Deck).options(selectinload(Deck.cards)).where(Deck.id == deck_id)
    )
    return result.scalar_one_or_none()


async def list_due_cards(
    session: AsyncSession,
    deck_id: int,
    *,
    limit: int,
) -> list[Card]:
    result = await session.execute(
        select(Card)
        .outerjoin(Progress)
        .options(selectinload(Card.progress))
        .where(
            Card.deck_id == deck_id,
            or_(Progress.due_at.is_(None), Progress.due_at <= datetime.now(UTC)),
        )
        .order_by(Progress.due_at, Card.id)
        .limit(limit)
    )
    return list(result.scalars())


async def review_card(session: AsyncSession, card_id: int, quality: int) -> Progress | None:
    card = await session.get(Card, card_id)
    if card is None:
        return None
    progress = await session.get(Progress, card_id) or Progress(card_id=card_id)
    updated = review(
        quality=quality,
        repetitions=progress.repetitions,
        interval_days=progress.interval_days,
        easiness=progress.easiness,
    )
    progress.repetitions = updated.repetitions
    progress.interval_days = updated.interval_days
    progress.easiness = updated.easiness
    progress.due_at = updated.due_at
    session.add(progress)
    await session.commit()
    await session.refresh(progress)
    return progress
