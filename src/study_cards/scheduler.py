from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class Schedule:
    repetitions: int
    interval_days: int
    easiness: float
    due_at: datetime


def review(*, quality: int, repetitions: int, interval_days: int, easiness: float) -> Schedule:
    if not 0 <= quality <= 5:
        raise ValueError("quality must be between 0 and 5")
    new_easiness = max(1.3, easiness + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if quality < 3:
        new_repetitions, new_interval = 0, 1
    else:
        new_repetitions = repetitions + 1
        if new_repetitions == 1:
            new_interval = 1
        elif new_repetitions == 2:
            new_interval = 6
        else:
            new_interval = max(1, round(interval_days * new_easiness))
    return Schedule(
        new_repetitions,
        new_interval,
        new_easiness,
        datetime.now(UTC) + timedelta(days=new_interval),
    )
