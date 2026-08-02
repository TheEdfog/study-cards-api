from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GeneratedCard(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    answer: str = Field(min_length=1, max_length=4000)


class GeneratedDeck(BaseModel):
    cards: list[GeneratedCard]


class DeckCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    source_text: str = Field(min_length=20, max_length=100_000)
    card_count: int = Field(default=8, ge=1, le=30)


class CardOut(GeneratedCard):
    model_config = ConfigDict(from_attributes=True)
    id: int


class DeckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    source_sha256: str
    created_at: datetime
    cards: list[CardOut]


class ReviewRequest(BaseModel):
    quality: int = Field(ge=0, le=5)


class ProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    card_id: int
    repetitions: int
    interval_days: int
    easiness: float
    due_at: datetime


class DueCardOut(CardOut):
    deck_id: int
    progress: ProgressOut | None
