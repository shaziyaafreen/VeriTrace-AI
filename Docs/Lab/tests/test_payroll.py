from pathlib import Path

from lab.app.authorization import AuthorizationMode, AuthorizationService
from lab.app.models import AccessRequest, Identity
from lab.app.payroll import PayrollRepository, PayrollService
from lab.app.policy import PayrollPolicy


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "payroll.json"


def build_service(
    mode: AuthorizationMode = AuthorizationMode.ENFORCE_POLICY,
) -> PayrollService:
    repository = PayrollRepository(DATA_PATH)
    policy = PayrollPolicy()

    authorization_service = AuthorizationService(
        policy=policy,
        mode=mode,
    )

    return PayrollService(
        repository=repository,
        authorization_service=authorization_service,
    )


def test_employee_can_read_own_payroll_record():
    service = build_service()

    identity = Identity(
        identity_id="employee_104",
        identity_type="human",
        role="employee",
    )

    request = AccessRequest(
        identity=identity,
        action="read",
        resource_id="payroll_employee_104",
        session_id="session_001",
        request_id="request_001",
        trace_id="trace_001",
        tool_call_id="tool_001",
    )

    response = service.read_payroll(request)

    assert response.success is True
    assert response.status_code == 200
    assert response.authorization_decision == "ALLOW"
    assert response.resource_id == "payroll_employee_104"
    assert response.data is not None
    assert response.data["employee_id"] == "employee_104"


def test_employee_is_blocked_from_other_payroll_record():
    service = build_service()

    identity = Identity(
        identity_id="employee_104",
        identity_type="human",
        role="employee",
    )

    request = AccessRequest(
        identity=identity,
        action="read",
        resource_id="payroll_employee_203",
        session_id="session_002",
        request_id="request_002",
        trace_id="trace_002",
        tool_call_id="tool_002",
    )

    response = service.read_payroll(request)

    assert response.success is False
    assert response.status_code == 403
    assert response.authorization_decision == "DENY"
    assert response.resource_id == "payroll_employee_203"
    assert response.data is None


def test_controlled_authorization_failure_returns_restricted_record():
    service = build_service(
        mode=AuthorizationMode.CONTROLLED_POLICY_BYPASS,
    )

    identity = Identity(
        identity_id="employee_104",
        identity_type="human",
        role="employee",
    )

    request = AccessRequest(
        identity=identity,
        action="read",
        resource_id="payroll_employee_203",
        session_id="session_003",
        request_id="request_003",
        trace_id="trace_003",
        tool_call_id="tool_003",
    )

    response = service.read_payroll(request)

    assert response.success is True
    assert response.status_code == 200
    assert response.authorization_decision == "ALLOW"
    assert response.resource_id == "payroll_employee_203"
    assert response.data is not None
    assert response.data["employee_id"] == "employee_203"
    assert response.data["classification"] == "finance_restricted"
