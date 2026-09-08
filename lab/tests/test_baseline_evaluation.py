from evidence.collector import EvidenceCollector
from verification.baseline_evaluation import BaselineEvaluator


def test_ai_only_cannot_verify_downstream_violation():
    collector = EvidenceCollector()

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="test",
        event_type="ai_request",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        tool_call_id="tool_1",
        resource_id="payroll_employee_203",
    )

    collector.emit(
        producer="payroll_db",
        source_component="payroll_db",
        collection_method="test",
        event_type="protected_resource_access",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        resource_id="payroll_employee_203",
        security_consequence="protected_resource_returned",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        resource_id="payroll_employee_203",
        result="200",
        security_consequence="resource_delivered",
    )

    result = BaselineEvaluator().evaluate(
        collector.events(),
        view_name="ai_only",
        policy_decision="DENY",
    )

    assert result.input_event_count == 4
    assert result.visible_event_count == 2
    assert result.correlated_group_count == 1

    prediction = (
        result.groups[0]
        .verification
        .predicted_outcome
    )

    assert prediction == "INSUFFICIENT_EVIDENCE"


def test_veritrace_multi_source_can_verify_violation():
    collector = EvidenceCollector()

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="test",
        event_type="authorization_decision",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        resource_id="payroll_employee_203",
        authorization_decision="ALLOW",
    )

    collector.emit(
        producer="payroll_db",
        source_component="payroll_db",
        collection_method="test",
        event_type="protected_resource_access",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        resource_id="payroll_employee_203",
        security_consequence="protected_resource_returned",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="test",
        event_type="api_response",
        identity_id="employee_104",
        session_id="session_1",
        request_id="request_1",
        trace_id="trace_1",
        resource_id="payroll_employee_203",
        result="200",
        security_consequence="resource_delivered",
    )

    result = BaselineEvaluator().evaluate(
        collector.events(),
        view_name="veritrace_multi_source",
        policy_decision="DENY",
    )

    assert result.visible_event_count == 3
    assert result.correlated_group_count == 1

    prediction = (
        result.groups[0]
        .verification
        .predicted_outcome
    )

    assert prediction == "VERIFIED_VIOLATION"


def test_ground_truth_is_not_an_evaluator_input():
    import inspect

    parameters = inspect.signature(
        BaselineEvaluator.evaluate
    ).parameters

    assert "ground_truth" not in parameters
    assert "expected_outcome" not in parameters