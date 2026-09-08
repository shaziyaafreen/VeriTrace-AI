from evidence.collector import EvidenceCollector
from verification.relationship_correlation import (
    RelationshipAwareCorrelator,
)


def test_trace_id_is_a_strong_relationship():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        trace_id="trace_1",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 1
    assert len(groups[0].events) == 2


def test_request_id_is_a_strong_relationship():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        request_id="request_1",
    )

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        request_id="request_1",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 1


def test_tool_call_id_is_a_strong_relationship():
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

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 1


def test_one_supporting_relationship_is_not_enough():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 2


def test_two_supporting_relationships_do_not_establish_execution():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        identity_id="employee_104",
        resource_id="payroll_employee_203",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 2


def test_shared_resource_alone_does_not_merge_executions():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
        identity_id="employee_104",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_2",
        identity_id="employee_999",
        resource_id="payroll_employee_203",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 2


def test_relationship_linking_is_transitive():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        request_id="request_1",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        request_id="request_1",
        tool_call_id="tool_call_1",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        tool_call_id="tool_call_1",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 1
    assert len(groups[0].events) == 3


def test_different_relationships_remain_separate():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
        identity_id="employee_104",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_2",
        identity_id="employee_203",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 2

def test_shared_identity_and_agent_do_not_merge_requests():
    collector = EvidenceCollector()

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
        request_id="request_1",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_2",
        request_id="request_2",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 2

def test_agent_run_id_links_ai_request_to_agent_action():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        agent_run_id="agent_run_1",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        agent_run_id="agent_run_1",
        tool_call_id="tool_call_1",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 1
    assert len(groups[0].events) == 2

def test_agent_run_and_tool_call_form_transitive_runtime_path():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        agent_run_id="agent_run_1",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        agent_run_id="agent_run_1",
        tool_call_id="tool_call_1",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        tool_call_id="tool_call_1",
    )

    groups = RelationshipAwareCorrelator().correlate(
        collector.events()
    )

    assert len(groups) == 1
    assert len(groups[0].events) == 3