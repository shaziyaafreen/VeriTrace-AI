from evidence.collector import EvidenceCollector
from verification.baselines import BaselineCorrelator


def emit_event(
    collector,
    *,
    observed_at,
    source_component="payroll_api",
    event_type="api_request",
    session_id=None,
    request_id=None,
    trace_id=None,
):
    return collector.emit(
        producer=source_component,
        source_component=source_component,
        collection_method="test",
        event_type=event_type,
        session_id=session_id,
        request_id=request_id,
        trace_id=trace_id,
        observed_at=observed_at,
    )


def test_timestamp_only_groups_nearby_events():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
        request_id="request_a",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00.500000+00:00",
        request_id="request_b",
    )

    result = BaselineCorrelator(
        timestamp_window_seconds=1.0
    ).correlate(
        collector.events(),
        view_name="timestamp_only",
    )

    assert len(result.groups) == 1
    assert len(result.groups[0].events) == 2
    assert (
        result.groups[0].correlation_method
        == "timestamp_only"
    )


def test_timestamp_only_separates_distant_events():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:03+00:00",
    )

    result = BaselineCorrelator(
        timestamp_window_seconds=1.0
    ).correlate(
        collector.events(),
        view_name="timestamp_only",
    )

    assert len(result.groups) == 2


def test_session_request_groups_by_request_id():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_a",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:05+00:00",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_b",
    )

    result = BaselineCorrelator().correlate(
        collector.events(),
        view_name="session_request",
    )

    assert len(result.groups) == 1
    assert len(result.groups[0].events) == 2
    assert (
        result.groups[0].correlation_method
        == "session_request"
    )


def test_session_request_ignores_trace_id():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
        request_id="request_1",
        trace_id="trace_a",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00.100000+00:00",
        request_id="request_1",
        trace_id="trace_b",
    )

    result = BaselineCorrelator().correlate(
        collector.events(),
        view_name="session_request",
    )

    assert len(result.groups) == 1


def test_timestamp_session_request_splits_distant_events():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
        request_id="request_1",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:05+00:00",
        request_id="request_1",
    )

    result = BaselineCorrelator(
        timestamp_window_seconds=1.0
    ).correlate(
        collector.events(),
        view_name="timestamp_session_request",
    )

    assert len(result.groups) == 2


def test_ai_only_removes_non_ai_sources():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
        source_component="agent_runtime",
        event_type="agent_action",
        trace_id="trace_1",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00.100000+00:00",
        source_component="authorization_service",
        event_type="authorization_decision",
        trace_id="trace_1",
    )

    result = BaselineCorrelator().correlate(
        collector.events(),
        view_name="ai_only",
    )

    assert result.input_event_count == 2
    assert result.visible_event_count == 1
    assert len(result.groups) == 1
    assert len(result.groups[0].events) == 1
    assert (
        result.groups[0].events[0].source_component
        == "agent_runtime"
    )


def test_veritrace_uses_explicit_trace_relationship():
    collector = EvidenceCollector()

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:00+00:00",
        request_id="request_a",
        trace_id="trace_1",
    )

    emit_event(
        collector,
        observed_at="2026-09-08T12:00:10+00:00",
        request_id="request_b",
        trace_id="trace_1",
    )

    result = BaselineCorrelator().correlate(
        collector.events(),
        view_name="veritrace_multi_source",
    )

    assert len(result.groups) == 1
    assert len(result.groups[0].events) == 2

    assert (
        result.groups[0].correlation_method
        == "veritrace_relationship_aware"
    )

def test_veritrace_can_link_by_tool_call_without_trace_or_request():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        tool_call_id="tool_call_1",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        tool_call_id="tool_call_1",
    )

    result = BaselineCorrelator().correlate(
        collector.events(),
        view_name="veritrace_multi_source",
    )

    assert len(result.groups) == 1
    assert len(result.groups[0].events) == 2


def test_veritrace_does_not_merge_on_resource_alone():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        resource_id="payroll_employee_203",
    )

    result = BaselineCorrelator().correlate(
        collector.events(),
        view_name="veritrace_multi_source",
    )

    assert len(result.groups) == 2