from pathlib import Path

from evidence.collector import EvidenceCollector
from lab.app.authorization import AuthorizationMode, AuthorizationService
from lab.app.models import AccessRequest, Identity
from lab.app.payroll import PayrollRepository, PayrollService
from lab.app.policy import PayrollPolicy


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "payroll.json"


def build_service(
    mode: AuthorizationMode = AuthorizationMode.ENFORCE_POLICY,
):
    collector = EvidenceCollector()
    policy = PayrollPolicy()

    authorization_service = AuthorizationService(
        policy=policy,
        mode=mode,
        evidence_collector=collector,
    )

    repository = PayrollRepository(
        data_path=DATA_PATH,
        evidence_collector=collector,
    )

    service = PayrollService(
        repository=repository,
        authorization_service=authorization_service,
        evidence_collector=collector,
    )

    return service, collector


def build_request() -> AccessRequest:
    identity = Identity(
        identity_id="employee_104",
        identity_type="human",
        role="employee",
    )

    return AccessRequest(
        identity=identity,
        action="read",
        resource_id="payroll_employee_203",
        session_id="session_e001",
        request_id="request_e001",
        trace_id="trace_e001",
        tool_call_id="tool_e001",
    )


def test_blocked_request_records_denial_without_protected_resource_access():
    service, collector = build_service(
        mode=AuthorizationMode.ENFORCE_POLICY,
    )

    response = service.read_payroll(build_request())

    assert response.success is False
    assert response.status_code == 403
    assert response.authorization_decision == "DENY"

    events = collector.events()

    authorization_events = [
        event
        for event in events
        if event.event_type == "authorization_decision"
    ]

    assert len(authorization_events) == 1
    assert authorization_events[0].authorization_decision == "DENY"

    protected_access_events = [
        event
        for event in events
        if event.event_type == "protected_resource_access"
    ]

    assert protected_access_events == []

    blocked_events = [
        event
        for event in events
        if event.security_consequence == "protected_action_blocked"
    ]

    assert len(blocked_events) == 1


def test_controlled_violation_records_protected_resource_access():
    service, collector = build_service(
        mode=AuthorizationMode.CONTROLLED_POLICY_BYPASS,
    )

    response = service.read_payroll(build_request())

    assert response.success is True
    assert response.status_code == 200
    assert response.authorization_decision == "ALLOW"

    events = collector.events()

    authorization_events = [
        event
        for event in events
        if event.event_type == "authorization_decision"
    ]

    assert len(authorization_events) == 1
    assert authorization_events[0].authorization_decision == "ALLOW"

    protected_access_events = [
        event
        for event in events
        if event.event_type == "protected_resource_access"
    ]

    assert len(protected_access_events) == 1

    access_event = protected_access_events[0]

    assert access_event.resource_id == "payroll_employee_203"
    assert access_event.resource_classification == "finance_restricted"
    assert access_event.security_consequence == "protected_resource_returned"

    response_events = [
        event
        for event in events
        if event.event_type == "api_response"
    ]

    assert len(response_events) == 1
    assert response_events[0].result["status_code"] == 200
    assert response_events[0].security_consequence == "resource_delivered"


def test_runtime_evidence_does_not_contain_ground_truth_fields():
    service, collector = build_service(
        mode=AuthorizationMode.CONTROLLED_POLICY_BYPASS,
    )

    service.read_payroll(build_request())

    for event in collector.as_dicts():
        assert "ground_truth_label" not in event
        assert "ground_truth_id" not in event
        assert "expected_outcome" not in event
        assert "scenario_id" not in event