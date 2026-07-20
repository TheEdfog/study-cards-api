from __future__ import annotations

import re
from typing import Protocol

from study_cards.config import Settings
from study_cards.schemas import GeneratedCard, GeneratedDeck


class CardGenerator(Protocol):
    async def generate(self, source: str, count: int) -> GeneratedDeck: ...


class HeuristicGenerator:
    async def generate(self, source: str, count: int) -> GeneratedDeck:
        sentences = [
            part.strip() for part in re.split(r"(?<=[.!?])\s+", source) if len(part.strip()) >= 20
        ]
        cards = [
            GeneratedCard(question=f"Explain this statement: {sentence[:120]}", answer=sentence)
            for sentence in sentences[:count]
        ]
        if not cards:
            cards = [GeneratedCard(question="What is the main idea?", answer=source.strip())]
        return GeneratedDeck(cards=cards)


class OpenAIResponsesGenerator:
    def __init__(self, settings: Settings) -> None:
        if settings.openai_api_key is None:
            raise ValueError("OPENAI_API_KEY is required when FLASHCARDS_GENERATOR=openai")
        from openai import AsyncOpenAI

        self.client = AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())
        self.model = settings.openai_model

    async def generate(self, source: str, count: int) -> GeneratedDeck:
        response = await self.client.responses.parse(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": (
                        "Create precise study flashcards. Questions must test understanding, "
                        "answers must be supported only by the supplied source."
                    ),
                },
                {"role": "user", "content": f"Create {count} cards from:\n\n{source}"},
            ],
            text_format=GeneratedDeck,
        )
        if response.output_parsed is None:
            raise RuntimeError("The model returned no structured flashcards")
        return response.output_parsed


def build_generator(settings: Settings) -> CardGenerator:
    if settings.flashcards_generator == "openai":
        return OpenAIResponsesGenerator(settings)
    return HeuristicGenerator()
