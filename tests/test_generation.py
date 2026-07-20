import pytest

from study_cards.generation import HeuristicGenerator


@pytest.mark.asyncio
async def test_heuristic_generation_is_bounded() -> None:
    source = "Broadcast sends a small table to every executor. Sort-merge shuffles both sides."
    result = await HeuristicGenerator().generate(source, count=1)
    assert len(result.cards) == 1
    assert "Broadcast" in result.cards[0].answer
