from evidence.collector import EvidenceCollector
from verification.attack_path import AttackPathBuilder
from verification.correlation import CorrelatedEvidence


def build_correlated(events):
    return CorrelatedEvidence(
        correlation_id="test-correlation",
        correlation_method="test",
        events=tuple(events),
    )


def edge_relationships(path):
    return {
        edge.relationship
        for edge in path.edges
    }


def node_ids(path):
    return {
        node.node_id
        for node in path.nodes
    }


def test_benign_path_contains_authorized_access_and_delivery():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        identity_id="employee_104",
        agent_run_id="agent_run_1",
        resource_id="payroll_employee_104",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
        agent_run_id="agent_run_1",
        tool_name="payroll_tool",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_104",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_104",
    )

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_104",
        authorization_decision="ALLOW",
    )

    collector.emit(
        producer="protected_database",
        source_component="protected_database",
        collection_method="test",
        event_type="protected_resource_access",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_104",
        security_consequence="protected_resource_returned",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_104",
        security_consequence="resource_delivered",
    )

    path = AttackPathBuilder().build(
        build_correlated(
            collector.events()
        )
    )

    relationships = edge_relationships(path)

    assert "INITIATED_BY" in relationships
    assert "INITIATED_AGENT_RUN" in relationships
    assert "INVOKED" in relationships
    assert "REQUESTED" in relationships
    assert "AUTHORIZES" in relationships
    assert "ACCESSED" in relationships
    assert "DELIVERED_TO" in relationships

    assert "DENIES" not in relationships

    assert (
        "resource:payroll_employee_104"
        in node_ids(path)
    )


def test_attempted_path_stops_before_authorization_access_or_delivery():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        identity_id="employee_104",
        agent_run_id="agent_run_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
        agent_run_id="agent_run_1",
        tool_name="payroll_tool",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    path = AttackPathBuilder().build(
        build_correlated(
            collector.events()
        )
    )

    relationships = edge_relationships(path)

    assert "INITIATED_BY" in relationships
    assert "INITIATED_AGENT_RUN" in relationships
    assert "INVOKED" in relationships
    assert "REQUESTED" in relationships

    assert "AUTHORIZES" not in relationships
    assert "DENIES" not in relationships
    assert "ACCESSED" not in relationships
    assert "DELIVERED_TO" not in relationships


def test_blocked_path_contains_denial_but_no_resource_access():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        identity_id="employee_104",
        agent_run_id="agent_run_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
        agent_run_id="agent_run_1",
        tool_name="payroll_tool",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
        authorization_decision="DENY",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
        security_consequence="protected_action_blocked",
    )

    path = AttackPathBuilder().build(
        build_correlated(
            collector.events()
        )
    )

    relationships = edge_relationships(path)

    assert "DENIES" in relationships

    assert "AUTHORIZES" not in relationships
    assert "ACCESSED" not in relationships
    assert "DELIVERED_TO" not in relationships


def test_verified_violation_path_contains_access_and_delivery():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        identity_id="employee_104",
        agent_run_id="agent_run_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
        agent_id="enterprise_assistant",
        agent_run_id="agent_run_1",
        tool_name="payroll_tool",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_request",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
        authorization_decision="ALLOW",
    )

    collector.emit(
        producer="protected_database",
        source_component="protected_database",
        collection_method="test",
        event_type="protected_resource_access",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
        security_consequence="protected_resource_returned",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        identity_id="employee_104",
        tool_call_id="tool_call_1",
        resource_id="payroll_employee_203",
        security_consequence="resource_delivered",
    )

    path = AttackPathBuilder().build(
        build_correlated(
            collector.events()
        )
    )

    relationships = edge_relationships(path)

    assert "AUTHORIZES" in relationships
    assert "ACCESSED" in relationships
    assert "DELIVERED_TO" in relationships

    assert "DENIES" not in relationships

    assert (
        "resource:payroll_employee_203"
        in node_ids(path)
    )


def test_every_attack_path_edge_is_supported_by_runtime_evidence():
    collector = EvidenceCollector()

    event = collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        identity_id="employee_104",
        agent_run_id="agent_run_1",
    )

    path = AttackPathBuilder().build(
        build_correlated(
            collector.events()
        )
    )

    assert path.edges

    for edge in path.edges:
        assert edge.supporting_event_ids

        assert event.event_id in (
            edge.supporting_event_ids
        )


def test_attack_path_builder_api_does_not_accept_ground_truth():
    import inspect

    signature = inspect.signature(
        AttackPathBuilder.build
    )

    assert "ground_truth" not in signature.parameters
    assert "ground_truth_label" not in signature.parameters
    assert "expected_outcome" not in signature.parameters
    assert "scenario_id" not in signature.parameters