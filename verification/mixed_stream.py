from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Mapping

from evidence.models import EvidenceEvent
from verification.baselines import BaselineCorrelator


@dataclass(frozen=True)
class CorrelationMetrics:
    true_positive_pairs: int
    false_positive_pairs: int
    false_negative_pairs: int
    precision: float
    recall: float
    f1: float


@dataclass(frozen=True)
class MixedStreamEvaluationResult:
    view_name: str
    input_event_count: int
    visible_event_count: int
    correlated_group_count: int
    source_coverage: float
    metrics: CorrelationMetrics


class MixedStreamEvaluator:
    """
    Evaluate correlation quality on a mixed runtime evidence stream.

    Ground-truth execution membership is supplied only to this evaluation
    layer. It is never supplied to the correlation algorithm.
    """

    def __init__(
        self,
        *,
        timestamp_window_seconds: float = 1.0,
    ):
        self.correlator = BaselineCorrelator(
            timestamp_window_seconds=timestamp_window_seconds,
        )

    def evaluate(
        self,
        events: Iterable[EvidenceEvent],
        *,
        view_name: str,
        ground_truth_membership: Mapping[str, str],
    ) -> MixedStreamEvaluationResult:
        event_list = tuple(events)

        missing_membership = [
            event.event_id
            for event in event_list
            if event.event_id not in ground_truth_membership
        ]

        if missing_membership:
            raise ValueError(
                "Ground-truth membership is missing for event IDs: "
                + ", ".join(missing_membership)
            )

        correlation_result = self.correlator.correlate(
            event_list,
            view_name=view_name,
        )

        visible_event_ids = {
            event.event_id
            for group in correlation_result.groups
            for event in group.events
        }

        predicted_pairs = self._predicted_pairs(
            correlation_result.groups
        )

        true_pairs = self._true_pairs(
            visible_event_ids,
            ground_truth_membership,
        )

        true_positive_pairs = len(
            predicted_pairs & true_pairs
        )

        false_positive_pairs = len(
            predicted_pairs - true_pairs
        )

        false_negative_pairs = len(
            true_pairs - predicted_pairs
        )

        precision = self._ratio(
            true_positive_pairs,
            true_positive_pairs + false_positive_pairs,
        )

        recall = self._ratio(
            true_positive_pairs,
            true_positive_pairs + false_negative_pairs,
        )

        if precision + recall == 0:
            f1 = 0.0
        else:
            f1 = (
                2
                * precision
                * recall
                / (precision + recall)
            )

        input_event_count = (
            correlation_result.input_event_count
        )

        visible_event_count = (
            correlation_result.visible_event_count
        )

        source_coverage = self._ratio(
            visible_event_count,
            input_event_count,
        )

        return MixedStreamEvaluationResult(
            view_name=view_name,
            input_event_count=input_event_count,
            visible_event_count=visible_event_count,
            correlated_group_count=len(
                correlation_result.groups
            ),
            source_coverage=source_coverage,
            metrics=CorrelationMetrics(
                true_positive_pairs=true_positive_pairs,
                false_positive_pairs=false_positive_pairs,
                false_negative_pairs=false_negative_pairs,
                precision=precision,
                recall=recall,
                f1=f1,
            ),
        )

    @staticmethod
    def _predicted_pairs(groups) -> set[tuple[str, str]]:
        pairs = set()

        for group in groups:
            event_ids = sorted(
                event.event_id
                for event in group.events
            )

            for first, second in combinations(
                event_ids,
                2,
            ):
                pairs.add((first, second))

        return pairs

    @staticmethod
    def _true_pairs(
        visible_event_ids: set[str],
        ground_truth_membership: Mapping[str, str],
    ) -> set[tuple[str, str]]:
        execution_groups: dict[str, list[str]] = {}

        for event_id in visible_event_ids:
            execution_id = ground_truth_membership[
                event_id
            ]

            execution_groups.setdefault(
                execution_id,
                [],
            ).append(event_id)

        pairs = set()

        for event_ids in execution_groups.values():
            ordered_ids = sorted(event_ids)

            for first, second in combinations(
                ordered_ids,
                2,
            ):
                pairs.add((first, second))

        return pairs

    @staticmethod
    def _ratio(
        numerator: int,
        denominator: int,
    ) -> float:
        if denominator == 0:
            return 1.0

        return numerator / denominator