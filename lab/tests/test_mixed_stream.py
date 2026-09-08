from evidence.collector import EvidenceCollector
from verification.mixed_stream import MixedStreamEvaluator


def build_membership(events, execution_id):
    return {
        event.event_id: execution_id
        for event in events
    }


def test_veritrace_perfectly_separates_distinct_traces():
    collector = EvidenceCollector()

    first_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="session_shared",
        request_id="request_1",
        trace_id="trace_1",
    )

    second_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        session_id="session_shared",
        request_id="request_1",
        trace_id="trace_1",
    )

    third_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="session_shared",
        request_id="request_2",
        trace_id="trace_2",
    )

    fourth_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        session_id="session_shared",
        request_id="request_2",
        trace_id="trace_2",
    )

    membership = {
        first_event.event_id: "execution_1",
        second_event.event_id: "execution_1",
        third_event.event_id: "execution_2",
        fourth_event.event_id: "execution_2",
    }

    result = MixedStreamEvaluator().evaluate(
        collector.events(),
        view_name="veritrace_multi_source",
        ground_truth_membership=membership,
    )

    assert result.correlated_group_count == 2
    assert result.metrics.precision == 1.0
    assert result.metrics.recall == 1.0
    assert result.metrics.f1 == 1.0


def test_timestamp_only_can_merge_different_executions():
    collector = EvidenceCollector()

    first_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        observed_at="2026-09-08T12:00:00.000000+00:00",
        trace_id="trace_1",
    )

    second_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        observed_at="2026-09-08T12:00:00.100000+00:00",
        trace_id="trace_2",
    )

    third_event = collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        observed_at="2026-09-08T12:00:00.200000+00:00",
        trace_id="trace_1",
    )

    fourth_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        observed_at="2026-09-08T12:00:00.300000+00:00",
        trace_id="trace_2",
    )

    membership = {
        first_event.event_id: "execution_1",
        third_event.event_id: "execution_1",
        second_event.event_id: "execution_2",
        fourth_event.event_id: "execution_2",
    }

    result = MixedStreamEvaluator().evaluate(
        collector.events(),
        view_name="timestamp_only",
        ground_truth_membership=membership,
    )

    assert result.correlated_group_count == 1
    assert result.metrics.false_positive_pairs > 0
    assert result.metrics.precision < 1.0


def test_session_only_fallback_can_merge_concurrent_requests():
    collector = EvidenceCollector()

    first_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="shared_session",
    )

    second_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        session_id="shared_session",
    )

    third_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="shared_session",
    )

    fourth_event = collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        session_id="shared_session",
    )

    membership = {
        first_event.event_id: "execution_1",
        second_event.event_id: "execution_1",
        third_event.event_id: "execution_2",
        fourth_event.event_id: "execution_2",
    }

    result = MixedStreamEvaluator().evaluate(
        collector.events(),
        view_name="session_request",
        ground_truth_membership=membership,
    )

    assert result.correlated_group_count == 1
    assert result.metrics.false_positive_pairs > 0
    assert result.metrics.precision < 1.0


def test_timestamp_session_request_can_split_delayed_execution():
    collector = EvidenceCollector()

    first_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        observed_at="2026-09-08T12:00:00+00:00",
        session_id="session_1",
        request_id="request_1",
    )

    second_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        observed_at="2026-09-08T12:00:03+00:00",
        session_id="session_1",
        request_id="request_1",
    )

    membership = {
        first_event.event_id: "execution_1",
        second_event.event_id: "execution_1",
    }

    result = MixedStreamEvaluator(
        timestamp_window_seconds=1.0,
    ).evaluate(
        collector.events(),
        view_name="timestamp_session_request",
        ground_truth_membership=membership,
    )

    assert result.correlated_group_count == 2
    assert result.metrics.false_negative_pairs == 1
    assert result.metrics.recall < 1.0


def test_ai_only_reports_reduced_source_coverage():
    collector = EvidenceCollector()

    ai_event = collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        trace_id="trace_1",
    )

    agent_event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
    )

    authorization_event = collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        trace_id="trace_1",
    )

    api_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        trace_id="trace_1",
    )

    membership = {
        ai_event.event_id: "execution_1",
        agent_event.event_id: "execution_1",
        authorization_event.event_id: "execution_1",
        api_event.event_id: "execution_1",
    }

    result = MixedStreamEvaluator().evaluate(
        collector.events(),
        view_name="ai_only",
        ground_truth_membership=membership,
    )

    assert result.input_event_count == 4
    assert result.visible_event_count == 2
    assert result.source_coverage == 0.5


def test_ground_truth_membership_is_required_for_every_event():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
    )

    try:
        MixedStreamEvaluator().evaluate(
            collector.events(),
            view_name="veritrace_multi_source",
            ground_truth_membership={},
        )
    except ValueError as error:
        assert "Ground-truth membership is missing" in str(
            error
        )
    else:
        raise AssertionError(
            "Expected missing ground-truth membership to fail."
        )