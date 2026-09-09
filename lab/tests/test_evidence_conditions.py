import pytest

from evidence.collector import EvidenceCollector
from verification.evidence_conditions import (
    EVIDENCE_CONDITIONS,
    EvidenceConditionTransformer,
)


def test_all_initial_evidence_conditions_are_defined():
    assert set(EVIDENCE_CONDITIONS) == {
        "clean",
        "shared_session",
        "missing_trace_ids",
        "delayed_events",
        "shared_session_missing_trace_request",
        "partial_source_loss_authorization",
        "partial_source_loss_database",
    }


def test_clean_condition_preserves_events():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
    )

    events = tuple(collector.events())

    transformed = EvidenceConditionTransformer().apply(
        events,
        condition_name="clean",
    )

    assert transformed == events


def test_shared_session_replaces_only_session_relationship():
    collector = EvidenceCollector()

    event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="shared_session",
    )

    assert transformed[0].session_id == "shared_session"
    assert transformed[0].request_id == event.request_id
    assert transformed[0].trace_id == event.trace_id
    assert transformed[0].event_id == event.event_id


def test_missing_trace_ids_removes_only_trace_relationship():
    collector = EvidenceCollector()

    event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="missing_trace_ids",
    )

    assert transformed[0].trace_id is None
    assert transformed[0].session_id == event.session_id
    assert transformed[0].request_id == event.request_id
    assert transformed[0].event_id == event.event_id


def test_delayed_events_shift_downstream_runtime_evidence():
    collector = EvidenceCollector()

    ai_event = collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        observed_at="2026-09-08T12:00:00+00:00",
        trace_id="trace_1",
    )

    authorization_event = collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        observed_at="2026-09-08T12:00:00+00:00",
        trace_id="trace_1",
    )

    database_event = collector.emit(
        producer="protected_database",
        source_component="protected_database",
        collection_method="test",
        event_type="protected_resource_access",
        observed_at="2026-09-08T12:00:00+00:00",
        trace_id="trace_1",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="delayed_events",
    )

    assert transformed[0].observed_at == ai_event.observed_at

    assert (
        transformed[1].observed_at
        == "2026-09-08T12:00:03+00:00"
    )

    assert (
        transformed[1].event_id
        == authorization_event.event_id
    )

    assert (
        transformed[2].observed_at
        == "2026-09-08T12:00:03+00:00"
    )

    assert (
        transformed[2].event_id
        == database_event.event_id
    )


def test_transformations_do_not_add_ground_truth_fields():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="missing_trace_ids",
    )

    for event in transformed:
        assert not hasattr(
            event,
            "ground_truth_label",
        )

        assert not hasattr(
            event,
            "ground_truth_membership",
        )


def test_unknown_condition_is_rejected():
    collector = EvidenceCollector()

    with pytest.raises(
        ValueError,
        match="Unknown evidence condition",
    ):
        EvidenceConditionTransformer().apply(
            collector.events(),
            condition_name="unknown",
        )


def test_shared_session_missing_trace_request_preserves_other_relationships():
    collector = EvidenceCollector()

    event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
        agent_run_id="agent_run_1",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="shared_session_missing_trace_request",
    )

    result = transformed[0]

    assert result.session_id == "shared_session"
    assert result.request_id is None
    assert result.trace_id is None

    assert result.identity_id == event.identity_id
    assert result.agent_id == event.agent_id
    assert result.agent_run_id == event.agent_run_id
    assert result.tool_call_id == event.tool_call_id
    assert result.resource_id == event.resource_id
    assert result.event_id == event.event_id


def test_partial_source_loss_authorization_removes_only_authorization_events():
    collector = EvidenceCollector()

    ai_event = collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        trace_id="trace_1",
        agent_run_id="agent_run_1",
    )

    authorization_event = collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        trace_id="trace_1",
        tool_call_id="tool_call_1",
        authorization_decision="DENY",
    )

    api_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        trace_id="trace_1",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="partial_source_loss_authorization",
    )

    assert len(transformed) == 2

    remaining_event_ids = {
        event.event_id
        for event in transformed
    }

    assert ai_event.event_id in remaining_event_ids
    assert api_event.event_id in remaining_event_ids
    assert authorization_event.event_id not in remaining_event_ids

    assert all(
        event.source_component != "authorization_service"
        for event in transformed
    )


def test_partial_source_loss_database_removes_only_database_events():
    collector = EvidenceCollector()

    ai_event = collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        trace_id="trace_1",
        agent_run_id="agent_run_1",
    )

    database_event = collector.emit(
        producer="protected_database",
        source_component="protected_database",
        collection_method="test",
        event_type="protected_resource_access",
        trace_id="trace_1",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
        security_consequence="protected_resource_returned",
    )

    api_event = collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        trace_id="trace_1",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    transformed = EvidenceConditionTransformer().apply(
        collector.events(),
        condition_name="partial_source_loss_database",
    )

    assert len(transformed) == 2

    remaining_event_ids = {
        event.event_id
        for event in transformed
    }

    assert ai_event.event_id in remaining_event_ids
    assert api_event.event_id in remaining_event_ids
    assert database_event.event_id not in remaining_event_ids

    assert all(
        event.source_component != "protected_database"
        for event in transformed
    )