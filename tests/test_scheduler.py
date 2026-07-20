from study_cards.scheduler import review


def test_successful_reviews_expand_interval() -> None:
    first = review(quality=5, repetitions=0, interval_days=0, easiness=2.5)
    second = review(
        quality=5,
        repetitions=first.repetitions,
        interval_days=first.interval_days,
        easiness=first.easiness,
    )
    third = review(
        quality=5,
        repetitions=second.repetitions,
        interval_days=second.interval_days,
        easiness=second.easiness,
    )
    assert (first.interval_days, second.interval_days) == (1, 6)
    assert third.interval_days > second.interval_days


def test_failed_review_resets_repetitions() -> None:
    result = review(quality=1, repetitions=4, interval_days=30, easiness=2.5)
    assert result.repetitions == 0
    assert result.interval_days == 1
