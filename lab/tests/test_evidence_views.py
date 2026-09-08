import pytest

from evidence.collector import EvidenceCollector
from verification.evidence_views import (
    EVIDENCE_VIEWS,
    get_evidence_view,
)


def test_all_experiment_001_evidence_views_are_defined():
    assert set(EVIDENCE_VIEWS) == {
        "timestamp_only",
        "session_request",
        "timestamp_session_request",
        "ai_only",
        "veritrace_multi_source",
    }


def test_timestamp_only_uses_only_timestamp_for_correlation():
    view = get_evidence_view("timestamp_only")

    assert view.correlation_fields == (
        "observed_at",
    )


def test_session_request_uses_only_session_and_request_relationships():
    view = get_evidence_view("session_request")

    assert view.correlation_fields == (
        "session_id",
        "request_id",
    )


def test_ai_only_filters_non_ai_runtime_sources():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent",
        source_component="agent_runtime",
        collection_method="direct_runtime_instrumentation",
        event_type="agent_action",
        trace_id="trace_1",
    )

    collector.emit(
        producer="authorization",
        source_component="authorization_service",
        collection_method="direct_runtime_instrumentation",
        event_type="authorization_decision",
        trace_id="trace_1",
        authorization_decision="DENY",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_response",
        trace_id="trace_1",
    )

    view = get_evidence_view("ai_only")

    filtered = view.filter_events(
        collector.events()
    )

    assert len(filtered) == 1
    assert filtered[0].source_component == "agent_runtime"


def test_veritrace_multi_source_keeps_all_runtime_sources():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent",
        source_component="agent_runtime",
        collection_method="direct_runtime_instrumentation",
        event_type="agent_action",
        trace_id="trace_1",
    )

    collector.emit(
        producer="authorization",
        source_component="authorization_service",
        collection_method="direct_runtime_instrumentation",
        event_type="authorization_decision",
        trace_id="trace_1",
        authorization_decision="DENY",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_response",
        trace_id="trace_1",
    )

    view = get_evidence_view(
        "veritrace_multi_source"
    )

    filtered = view.filter_events(
        collector.events()
    )

    assert len(filtered) == 3


def test_unknown_evidence_view_is_rejected():
    with pytest.raises(
        ValueError,
        match="Unknown evidence view",
    ):
        get_evidence_view("unknown_method")

def test_ai_only_keeps_ai_application_and_agent_runtime():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        trace_id="trace_1",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
    )

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        trace_id="trace_1",
    )

    view = get_evidence_view("ai_only")

    visible = view.filter_events(
        collector.events()
    )

    assert len(visible) == 2

    assert {
        event.source_component
        for event in visible
    } == {
        "ai_application",
        "agent_runtime",
    }
