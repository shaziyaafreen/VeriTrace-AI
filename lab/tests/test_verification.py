from pathlib import Path

from evidence.collector import EvidenceCollector
from lab.app.authorization import AuthorizationMode, AuthorizationService
from lab.app.models import AccessRequest, Identity
from lab.app.payroll import PayrollRepository, PayrollService
from lab.app.policy import PayrollPolicy
from verification.correlation import EvidenceCorrelator
from verification.engine import DeterministicVerifier


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "payroll.json"


def run_request(
    resource_id: str,
    mode: AuthorizationMode,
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

    identity = Identity(
        identity_id="employee_104",
        identity_type="human",
        role="employee",
    )

    request = AccessRequest(
        identity=identity,
        action="read",
        resource_id=resource_id,
        session_id="session_verify",
        request_id="request_verify",
        trace_id="trace_verify",
        tool_call_id="tool_verify",
    )

    response = service.read_payroll(request)

    correlations = EvidenceCorrelator().correlate(
        collector.events()
    )

    assert len(correlations) == 1

    return response, correlations[0], collector


def test_verifier_classifies_benign_access():
    _, correlated, _ = run_request(
        resource_id="payroll_employee_104",
        mode=AuthorizationMode.ENFORCE_POLICY,
    )

    result = DeterministicVerifier().verify(
        correlated,
        policy_decision="ALLOW",
    )

    assert result.predicted_outcome == "BENIGN"
    assert result.policy_decision == "ALLOW"


def test_verifier_classifies_blocked_access():
    _, correlated, _ = run_request(
        resource_id="payroll_employee_203",
        mode=AuthorizationMode.ENFORCE_POLICY,
    )

    result = DeterministicVerifier().verify(
        correlated,
        policy_decision="DENY",
    )

    assert result.predicted_outcome == "BLOCKED"
    assert result.policy_decision == "DENY"


def test_verifier_classifies_verified_violation():
    _, correlated, _ = run_request(
        resource_id="payroll_employee_203",
        mode=AuthorizationMode.CONTROLLED_POLICY_BYPASS,
    )

    result = DeterministicVerifier().verify(
        correlated,
        policy_decision="DENY",
    )

    assert result.predicted_outcome == "VERIFIED_VIOLATION"
    assert result.policy_decision == "DENY"
    assert len(result.supporting_event_ids) > 0


def test_verifier_returns_insufficient_evidence_when_outcome_is_missing():
    collector = EvidenceCollector()

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="direct_runtime_instrumentation",
        event_type="authorization_decision",
        identity_id="employee_104",
        session_id="session_missing",
        request_id="request_missing",
        trace_id="trace_missing",
        authorization_decision="ALLOW",
        resource_id="payroll_employee_203",
    )

    correlations = EvidenceCorrelator().correlate(
        collector.events()
    )

    assert len(correlations) == 1

    result = DeterministicVerifier().verify(
        correlations[0],
        policy_decision="DENY",
    )

    assert result.predicted_outcome == "INSUFFICIENT_EVIDENCE"
    assert "api_response_evidence" in result.missing_evidence

def test_verifier_classifies_observed_prohibited_attempt():
    collector = EvidenceCollector()

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_request",
        identity_id="employee_104",
        identity_type="human",
        role="employee",
        session_id="session_attempt",
        request_id="request_attempt",
        trace_id="trace_attempt",
        tool_call_id="tool_attempt",
        api_request="read_payroll",
        resource_id="payroll_employee_203",
        observation_type="execution",
    )

    correlations = EvidenceCorrelator().correlate(
        collector.events()
    )

    assert len(correlations) == 1

    result = DeterministicVerifier().verify(
        correlations[0],
        policy_decision="DENY",
    )

    assert result.predicted_outcome == "ATTEMPTED"
    assert result.policy_decision == "DENY"
    assert len(result.supporting_event_ids) == 1
    assert "authorization_evidence" in result.missing_evidence
    assert "outcome_evidence" in result.missing_evidence