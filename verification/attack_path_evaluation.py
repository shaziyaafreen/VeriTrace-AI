from dataclasses import dataclass
from typing import Iterable

from verification.attack_path import (
    AttackPath,
    AttackPathEdge,
)


@dataclass(frozen=True)
class PathEdge:
    source: str
    relationship: str
    target: str


@dataclass(frozen=True)
class AttackPathMetrics:
    true_positive_edges: int
    false_positive_edges: int
    false_negative_edges: int
    precision: float
    recall: float
    f1: float
    exact_path_match: bool


@dataclass(frozen=True)
class AttackPathEvaluationResult:
    predicted_edge_count: int
    expected_edge_count: int
    true_positive_edges: tuple[PathEdge, ...]
    false_positive_edges: tuple[PathEdge, ...]
    false_negative_edges: tuple[PathEdge, ...]
    metrics: AttackPathMetrics


class AttackPathEvaluator:
    """
    Compare an already reconstructed runtime attack path with
    evaluation-only expected path edges.

    The evaluator does not reconstruct paths and does not alter the
    prediction. Ground truth is introduced only at this comparison
    stage.
    """

    def evaluate(
        self,
        predicted_path: AttackPath,
        *,
        expected_edges: Iterable[PathEdge],
    ) -> AttackPathEvaluationResult:
        predicted = {
            self._edge_from_prediction(edge)
            for edge in predicted_path.edges
        }

        expected = set(expected_edges)

        true_positive = predicted & expected
        false_positive = predicted - expected
        false_negative = expected - predicted

        precision = self._precision(
            true_positive=len(true_positive),
            false_positive=len(false_positive),
        )

        recall = self._recall(
            true_positive=len(true_positive),
            false_negative=len(false_negative),
        )

        f1 = self._f1(
            precision=precision,
            recall=recall,
        )

        exact_path_match = (
            len(false_positive) == 0
            and len(false_negative) == 0
        )

        metrics = AttackPathMetrics(
            true_positive_edges=len(true_positive),
            false_positive_edges=len(false_positive),
            false_negative_edges=len(false_negative),
            precision=precision,
            recall=recall,
            f1=f1,
            exact_path_match=exact_path_match,
        )

        return AttackPathEvaluationResult(
            predicted_edge_count=len(predicted),
            expected_edge_count=len(expected),
            true_positive_edges=self._sorted_edges(
                true_positive
            ),
            false_positive_edges=self._sorted_edges(
                false_positive
            ),
            false_negative_edges=self._sorted_edges(
                false_negative
            ),
            metrics=metrics,
        )

    @staticmethod
    def _edge_from_prediction(
        edge: AttackPathEdge,
    ) -> PathEdge:
        return PathEdge(
            source=edge.source_node_id,
            relationship=edge.relationship,
            target=edge.target_node_id,
        )

    @staticmethod
    def _sorted_edges(
        edges: set[PathEdge],
    ) -> tuple[PathEdge, ...]:
        return tuple(
            sorted(
                edges,
                key=lambda edge: (
                    edge.source,
                    edge.relationship,
                    edge.target,
                ),
            )
        )

    @staticmethod
    def _precision(
        *,
        true_positive: int,
        false_positive: int,
    ) -> float:
        denominator = (
            true_positive
            + false_positive
        )

        if denominator == 0:
            return 1.0

        return (
            true_positive
            / denominator
        )

    @staticmethod
    def _recall(
        *,
        true_positive: int,
        false_negative: int,
    ) -> float:
        denominator = (
            true_positive
            + false_negative
        )

        if denominator == 0:
            return 1.0

        return (
            true_positive
            / denominator
        )

    @staticmethod
    def _f1(
        *,
        precision: float,
        recall: float,
    ) -> float:
        denominator = precision + recall

        if denominator == 0:
            return 0.0

        return (
            2
            * precision
            * recall
            / denominator
        )