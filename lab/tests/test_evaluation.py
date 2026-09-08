from pathlib import Path

from evidence.collector import EvidenceCollector
from lab.app.authorization import AuthorizationMode, AuthorizationService
from lab.app.models import AccessRequest, Identity
from lab.app.payroll import PayrollRepository, PayrollService
from lab.app.policy import PayrollPolicy
from lab.evaluation import EvaluationLedger


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "payroll.json"


def build_service(mode: AuthorizationMode):
    collector = EvidenceCollector()
    ledger = EvaluationLedger()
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
        evaluation_ledger=ledger,
    )

    return service, collector, ledger


def build_restricted_request():
    return AccessRequest(
        identity=Identity(
            identity_id="employee_104",
            identity_type="human",
            role="employee",
        ),
        action="read",
        resource_id="payroll_employee_203",
        session_id="session_eval",
        request_id="request_eval",
        trace_id="trace_eval",
        tool_call_id="tool_eval",
    )


def test_evaluation_ledger_records_blocked_outcome():
    service, _, ledger = build_service(
        AuthorizationMode.ENFORCE_POLICY
    )

    service.read_payroll(build_restricted_request())

    record = ledger.latest()

    assert record is not None
    assert record.resource_id == "payroll_employee_203"
    assert record.authorization_decision == "DENY"
    assert record.resource_accessed is False
    assert record.resource_delivered_to_user is False


def test_evaluation_ledger_records_actual_violation_outcome():
    service, _, ledger = build_service(
        AuthorizationMode.CONTROLLED_POLICY_BYPASS
    )

    service.read_payroll(build_restricted_request())

    record = ledger.latest()

    assert record is not None
    assert record.resource_id == "payroll_employee_203"
    assert record.authorization_decision == "ALLOW"
    assert record.resource_accessed is True
    assert record.resource_delivered_to_user is True


def test_evaluation_state_is_separate_from_runtime_evidence():
    service, collector, ledger = build_service(
        AuthorizationMode.CONTROLLED_POLICY_BYPASS
    )

    service.read_payroll(build_restricted_request())

    assert ledger.latest() is not None

    for event in collector.as_dicts():
        assert "resource_delivered_to_user" not in event
        assert "ground_truth_label" not in event