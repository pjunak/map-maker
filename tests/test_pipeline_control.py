"""Cancellation helpers every long operation shares (ADR-0064)."""

import pytest

from map_maker.terrain.pipeline.control import (
    CancellationToken,
    GenerationCancelled,
    cancellable_progress,
)


def test_progress_checks_both_sides_of_callback_and_cancelled_tokens_stay_cancelled() -> None:
    token = CancellationToken()
    seen: list[str] = []

    def stop(_fraction: float, message: str) -> None:
        seen.append(message)
        token.cancel()

    report = cancellable_progress(stop, token)
    assert report is not None
    with pytest.raises(GenerationCancelled):
        report(0.5, "request stop")
    with pytest.raises(GenerationCancelled):
        report(1.0, "must not report completion")
    token.cancel()
    with pytest.raises(GenerationCancelled):
        token.checkpoint()
    assert seen == ["request stop"]
    assert not CancellationToken().is_cancelled
