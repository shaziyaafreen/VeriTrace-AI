from dataclasses import dataclass
from typing import Iterable

from evidence.models import EvidenceEvent
from verification.baselines import BaselineCorrelator
from verification.engine import (
    DeterministicVerifier,
    VerificationResult,
)


@dataclass(frozen=True)
class BaselineGroupEvaluation:
    correlation_id: str
    correlation_method: str
    event_count: int
    verification: VerificationResult


@dataclass(frozen=True)
class BaselineEvaluationResult:
    view_name: str
    input_event_count: int
    visible_event_count: int
    correlated_group_count: int
    groups: tuple[BaselineGroupEvaluation, ...]


class BaselineEvaluator:
    """
    Evaluate evidence after applying one experimental evidence view.

    This layer deliberately keeps correlation separate from policy
    verification. Ground truth is not accepted as input.
    """

    def __init__(
        self,
        *,
        timestamp_window_seconds: float = 1.0,
    ):
        self.correlator = BaselineCorrelator(
            timestamp_window_seconds=timestamp_window_seconds,
        )
        self.verifier = DeterministicVerifier()

    def evaluate(
        self,
        events: Iterable[EvidenceEvent],
        *,
        view_name: str,
        policy_decision: str,
    ) -> BaselineEvaluationResult:
        correlation_result = self.correlator.correlate(
            events,
            view_name=view_name,
        )

        group_results = []

        for group in correlation_result.groups:
            verification = self.verifier.verify(
                group,
                policy_decision=policy_decision,
            )

            group_results.append(
                BaselineGroupEvaluation(
                    correlation_id=group.correlation_id,
                    correlation_method=group.correlation_method,
                    event_count=len(group.events),
                    verification=verification,
                )
            )

        return BaselineEvaluationResult(
            view_name=view_name,
            input_event_count=(
                correlation_result.input_event_count
            ),
            visible_event_count=(
                correlation_result.visible_event_count
            ),
            correlated_group_count=len(
                correlation_result.groups
            ),
            groups=tuple(group_results),
        )