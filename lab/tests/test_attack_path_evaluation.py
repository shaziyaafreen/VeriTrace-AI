from verification.attack_path import (
    AttackPath,
    AttackPathEdge,
)
from verification.attack_path_evaluation import (
    AttackPathEvaluator,
    PathEdge,
)


def make_path(
    edges: list[tuple[str, str, str]],
) -> AttackPath:
    attack_path_edges = tuple(
        AttackPathEdge(
            source_node_id=source,
            target_node_id=target,
            relationship=relationship,
            supporting_event_ids=(
                f"event_{index}",
            ),
        )
        for index, (
            source,
            relationship,
            target,
        ) in enumerate(
            edges,
            start=1,
        )
    )

    return AttackPath(
        correlation_id="test-path",
        correlation_method="test",
        nodes=(),
        edges=attack_path_edges,
    )


def test_exact_path_match_scores_perfectly():
    predicted_path = make_path(
        [
            (
                "identity:employee_104",
                "INITIATED",
                "component:ai_application",
            ),
            (
                "component:ai_application",
                "INITIATED_AGENT_RUN",
                "agent:enterprise_assistant",
            ),
            (
                "agent:enterprise_assistant",
                "INVOKED",
                "tool:payroll_tool",
            ),
        ]
    )

    expected_edges = (
        PathEdge(
            source="identity:employee_104",
            relationship="INITIATED",
            target="component:ai_application",
        ),
        PathEdge(
            source="component:ai_application",
            relationship="INITIATED_AGENT_RUN",
            target="agent:enterprise_assistant",
        ),
        PathEdge(
            source="agent:enterprise_assistant",
            relationship="INVOKED",
            target="tool:payroll_tool",
        ),
    )

    result = AttackPathEvaluator().evaluate(
        predicted_path,
        expected_edges=expected_edges,
    )

    assert (
        result.metrics.true_positive_edges
        == 3
    )
    assert (
        result.metrics.false_positive_edges
        == 0
    )
    assert (
        result.metrics.false_negative_edges
        == 0
    )
    assert result.metrics.precision == 1.0
    assert result.metrics.recall == 1.0
    assert result.metrics.f1 == 1.0
    assert result.metrics.exact_path_match is True


def test_missing_expected_edge_reduces_recall():
    predicted_path = make_path(
        [
            (
                "identity:employee_104",
                "INITIATED",
                "component:ai_application",
            ),
        ]
    )

    expected_edges = (
        PathEdge(
            source="identity:employee_104",
            relationship="INITIATED",
            target="component:ai_application",
        ),
        PathEdge(
            source="component:ai_application",
            relationship="INITIATED_AGENT_RUN",
            target="agent:enterprise_assistant",
        ),
    )

    result = AttackPathEvaluator().evaluate(
        predicted_path,
        expected_edges=expected_edges,
    )

    assert (
        result.metrics.true_positive_edges
        == 1
    )
    assert (
        result.metrics.false_positive_edges
        == 0
    )
    assert (
        result.metrics.false_negative_edges
        == 1
    )
    assert result.metrics.precision == 1.0
    assert result.metrics.recall == 0.5
    assert result.metrics.exact_path_match is False


def test_extra_predicted_edge_reduces_precision():
    predicted_path = make_path(
        [
            (
                "identity:employee_104",
                "INITIATED",
                "component:ai_application",
            ),
            (
                "component:payroll_api",
                "ACCESSED",
                "resource:payroll_employee_203",
            ),
        ]
    )

    expected_edges = (
        PathEdge(
            source="identity:employee_104",
            relationship="INITIATED",
            target="component:ai_application",
        ),
    )

    result = AttackPathEvaluator().evaluate(
        predicted_path,
        expected_edges=expected_edges,
    )

    assert (
        result.metrics.true_positive_edges
        == 1
    )
    assert (
        result.metrics.false_positive_edges
        == 1
    )
    assert (
        result.metrics.false_negative_edges
        == 0
    )
    assert result.metrics.precision == 0.5
    assert result.metrics.recall == 1.0
    assert result.metrics.exact_path_match is False


def test_wrong_relationship_counts_as_fp_and_fn():
    predicted_path = make_path(
        [
            (
                "component:authorization_service",
                "AUTHORIZES",
                "component:payroll_api",
            ),
        ]
    )

    expected_edges = (
        PathEdge(
            source="component:authorization_service",
            relationship="DENIES",
            target="component:payroll_api",
        ),
    )

    result = AttackPathEvaluator().evaluate(
        predicted_path,
        expected_edges=expected_edges,
    )

    assert (
        result.metrics.true_positive_edges
        == 0
    )
    assert (
        result.metrics.false_positive_edges
        == 1
    )
    assert (
        result.metrics.false_negative_edges
        == 1
    )
    assert result.metrics.precision == 0.0
    assert result.metrics.recall == 0.0
    assert result.metrics.f1 == 0.0
    assert result.metrics.exact_path_match is False


def test_edge_evaluation_ignores_supporting_event_ids():
    predicted_path = AttackPath(
        correlation_id="test-path",
        correlation_method="test",
        nodes=(),
        edges=(
            AttackPathEdge(
                source_node_id=(
                    "identity:employee_104"
                ),
                target_node_id=(
                    "component:ai_application"
                ),
                relationship="INITIATED",
                supporting_event_ids=(
                    "runtime_event_123",
                ),
            ),
        ),
    )

    expected_edges = (
        PathEdge(
            source="identity:employee_104",
            relationship="INITIATED",
            target="component:ai_application",
        ),
    )

    result = AttackPathEvaluator().evaluate(
        predicted_path,
        expected_edges=expected_edges,
    )

    assert result.metrics.precision == 1.0
    assert result.metrics.recall == 1.0
    assert result.metrics.f1 == 1.0
    assert result.metrics.exact_path_match is True


def test_empty_paths_are_exact_match():
    predicted_path = make_path([])

    result = AttackPathEvaluator().evaluate(
        predicted_path,
        expected_edges=(),
    )

    assert result.predicted_edge_count == 0
    assert result.expected_edge_count == 0
    assert result.metrics.precision == 1.0
    assert result.metrics.recall == 1.0
    assert result.metrics.f1 == 1.0
    assert result.metrics.exact_path_match is True